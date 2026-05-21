#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable


FRONTMATTER_NAME_RE = re.compile(r"^name:\s*['\"]?([^'\"\n]+)['\"]?\s*$", re.MULTILINE)
FRONTMATTER_DESCRIPTION_RE = re.compile(
    r"^description:\s*(?:>\s*)?(.*?)(?:\n---|\Z)",
    re.MULTILINE | re.DOTALL,
)


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    weight: int
    message: str


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def run_quiet(cmd: list[str]) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
    except Exception as exc:
        return 1, str(exc)
    return proc.returncode, proc.stdout.strip()


def parse_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", ""
    end = text.find("\n---", 3)
    if end == -1:
        return "", ""
    block = text[3:end]
    name_match = FRONTMATTER_NAME_RE.search(block)
    description_match = FRONTMATTER_DESCRIPTION_RE.search(text[: end + 4])
    name = name_match.group(1).strip() if name_match else ""
    description = ""
    if description_match:
        description = " ".join(
            line.strip()
            for line in description_match.group(1).splitlines()
            if line.strip()
        )
    return name, description


def grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def status_for(score: int) -> str:
    if score >= 80:
        return "ok"
    if score >= 60:
        return "partial"
    return "fail"


def score_checks(checks: list[Check]) -> int:
    total = sum(check.weight for check in checks)
    if total <= 0:
        return 0
    earned = sum(check.weight for check in checks if check.ok)
    return round((earned / total) * 100)


def normalize_rel(path: Path, plugin_root: Path) -> str:
    try:
        return str(path.resolve().relative_to(plugin_root.resolve()))
    except ValueError:
        return str(path)


def artifact_kind(path: Path, plugin_root: Path) -> str:
    rel = normalize_rel(path, plugin_root)
    parts = Path(rel).parts
    if len(parts) >= 3 and parts[0] == "skills" and parts[-1] == "SKILL.md":
        return "skill"
    if len(parts) >= 2 and parts[0] == "references" and path.suffix == ".md":
        return "reference"
    if len(parts) >= 2 and parts[0] == "scripts":
        return "script"
    if rel == "SKILL_INDEX.md":
        return "index"
    if rel == "Makefile":
        return "makefile"
    if rel in {"README.md", "DISCOVERY.md", "EXAMPLES.md"}:
        return "doc"
    if rel == ".codex-plugin/plugin.json":
        return "metadata"
    return "other"


def evaluate_skill(path: Path, plugin_root: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "skill file exists")], ["missing skill file"]
    text = path.read_text(encoding="utf-8")
    name, description = parse_frontmatter(text)
    folder = path.parent.name
    checks = [
        Check("frontmatter name", bool(name), 15, "frontmatter has name"),
        Check("name matches folder", name == folder, 15, "frontmatter name matches folder"),
        Check("description", bool(description), 15, "frontmatter has description"),
        Check(
            "trigger language",
            "Use when" in description or "Triggers:" in description,
            10,
            "description names trigger language",
        ),
        Check(
            "skip condition",
            re.search(r"##\s*Skip|Skip when|Skip When", text, re.IGNORECASE) is not None,
            15,
            "body has skip condition",
        ),
        Check(
            "workflow",
            re.search(
                r"##[^\n]*(Workflow|Commands|Recommended|Process|Steps)",
                text,
                re.IGNORECASE,
            )
            is not None,
            15,
            "body has workflow or commands",
        ),
        Check(
            "validation",
            re.search(r"##\s*Validation", text, re.IGNORECASE) is not None,
            15,
            "body has validation section",
        ),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_reference(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "reference file exists")], ["missing reference file"]
    text = path.read_text(encoding="utf-8")
    checks = [
        Check("title", text.lstrip().startswith("# "), 20, "reference has H1 title"),
        Check(
            "purpose",
            "Purpose:" in text or "Use this" in text or "Goal:" in text,
            25,
            "reference states purpose",
        ),
        Check(
            "evidence",
            "Source" in text or "Evidence" in text or "Last reviewed" in text or "Validation" in text,
            25,
            "reference has evidence, review, or validation cue",
        ),
        Check(
            "handoff",
            "Next" in text or "Open Questions" in text or "Validation" in text or "Workflow" in text,
            15,
            "reference supports future handoff",
        ),
        Check("not tiny", len(text.split()) >= 60, 15, "reference is substantive enough"),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_script(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "script file exists")], ["missing script file"]
    text = path.read_text(encoding="utf-8")
    checks = [
        Check("shebang", text.startswith("#!"), 15, "script has shebang"),
        Check("executable", os.access(path, os.X_OK), 15, "script is executable"),
    ]
    if path.suffix == ".py":
        code, out = run_quiet([sys.executable, "-m", "py_compile", str(path)])
        checks.append(Check("python syntax", code == 0, 45, "python syntax compiles"))
        checks.append(Check("main guard", "if __name__" in text, 25, "python script has main guard"))
        if code != 0:
            findings.append(out.splitlines()[-1] if out else "python syntax failed")
    elif path.suffix == ".sh":
        code, out = run_quiet(["bash", "-n", str(path)])
        checks.append(Check("shell syntax", code == 0, 60, "shell syntax passes bash -n"))
        checks.append(Check("strict mode", "set -euo pipefail" in text, 10, "shell script uses strict mode"))
        if code != 0:
            findings.append(out.splitlines()[-1] if out else "shell syntax failed")
    else:
        checks.append(Check("known script type", False, 70, "script has known extension"))
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_doc(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "doc file exists")], ["missing doc file"]
    text = path.read_text(encoding="utf-8")
    checks = [
        Check("title", text.lstrip().startswith("# "), 30, "doc has H1 title"),
        Check("subsections", len(re.findall(r"^##\s+", text, flags=re.MULTILINE)) >= 2, 30, "doc has sections"),
        Check("commands or links", "```" in text or "](" in text, 20, "doc has commands or links"),
        Check("not tiny", len(text.split()) >= 80, 20, "doc is substantive enough"),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_index(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "index file exists")], ["missing index file"]
    text = path.read_text(encoding="utf-8")
    checks = [
        Check("title", text.lstrip().startswith("# "), 20, "index has H1 title"),
        Check("installed marker", "Installed skills:" in text, 25, "index has installed skills marker"),
        Check("skill refs", len(re.findall(r"`\$[a-z0-9-]+`", text)) >= 10, 25, "index lists skill refs"),
        Check("references", "references/" in text or "DISCOVERY.md" in text, 20, "index points to references"),
        Check("not tiny", len(text.split()) >= 80, 10, "index is substantive enough"),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_makefile(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "Makefile exists")], ["missing Makefile"]
    text = path.read_text(encoding="utf-8")
    checks = [
        Check("phony", ".PHONY:" in text, 20, "Makefile declares phony targets"),
        Check("help", re.search(r"^help:", text, re.MULTILINE) is not None, 20, "Makefile has help target"),
        Check("ci", re.search(r"^ci:", text, re.MULTILINE) is not None, 20, "Makefile has ci target"),
        Check("validate", re.search(r"^validate:", text, re.MULTILINE) is not None, 15, "Makefile has validate target"),
        Check("install", re.search(r"^install:", text, re.MULTILINE) is not None, 15, "Makefile has install target"),
        Check("feedback", re.search(r"^feedback:", text, re.MULTILINE) is not None, 10, "Makefile has feedback target"),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_metadata(path: Path) -> tuple[list[Check], list[str]]:
    findings: list[str] = []
    if not path.exists():
        return [Check("exists", False, 100, "metadata file exists")], ["missing metadata file"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [Check("json", False, 100, "metadata is valid JSON")], [str(exc)]
    interface = data.get("interface") if isinstance(data, dict) else {}
    checks = [
        Check("name", bool(data.get("name")), 20, "metadata has plugin name"),
        Check("description", bool(data.get("description")), 20, "metadata has description"),
        Check("skills path", bool(data.get("skills")), 20, "metadata declares skills path"),
        Check(
            "default prompt",
            isinstance(interface, dict) and bool(interface.get("defaultPrompt")),
            25,
            "metadata has defaultPrompt",
        ),
        Check(
            "capabilities",
            isinstance(interface, dict) and bool(interface.get("capabilities")),
            15,
            "metadata declares capabilities",
        ),
    ]
    findings.extend(check.message for check in checks if not check.ok)
    return checks, findings


def evaluate_artifact(path: Path, plugin_root: Path) -> dict[str, Any]:
    kind = artifact_kind(path, plugin_root)
    if kind == "skill":
        checks, findings = evaluate_skill(path, plugin_root)
    elif kind == "reference":
        checks, findings = evaluate_reference(path)
    elif kind == "script":
        checks, findings = evaluate_script(path)
    elif kind == "metadata":
        checks, findings = evaluate_metadata(path)
    elif kind == "index":
        checks, findings = evaluate_index(path)
    elif kind == "makefile":
        checks, findings = evaluate_makefile(path)
    else:
        checks, findings = evaluate_doc(path)
    score = score_checks(checks)
    return {
        "path": normalize_rel(path, plugin_root),
        "kind": kind,
        "score": score,
        "grade": grade(score),
        "status": status_for(score),
        "checks": [check.__dict__ for check in checks],
        "findings": findings,
    }


def scan_artifacts(plugin_root: Path) -> list[Path]:
    paths: list[Path] = []
    paths.extend(sorted(plugin_root.glob("skills/*/SKILL.md")))
    paths.extend(sorted(plugin_root.glob("references/*.md")))
    paths.extend(sorted(path for path in plugin_root.glob("scripts/*") if path.is_file()))
    for rel in ["README.md", "DISCOVERY.md", "EXAMPLES.md", "SKILL_INDEX.md", ".codex-plugin/plugin.json", "Makefile"]:
        path = plugin_root / rel
        if path.is_file():
            paths.append(path)
    return paths


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            obj = json.loads(raw)
        except Exception:
            continue
        if isinstance(obj, dict):
            rows.append(obj)
    return rows


def write_jsonl(path: Path, entry: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")


def summarize_batch(entry: dict[str, Any]) -> dict[str, Any]:
    artifacts = entry.get("artifacts") or []
    grade_counts = Counter(str(a.get("grade") or "?") for a in artifacts if isinstance(a, dict))
    status_counts = Counter(str(a.get("status") or "unknown") for a in artifacts if isinstance(a, dict))
    scores = [int(a.get("score") or 0) for a in artifacts if isinstance(a, dict)]
    average = round(sum(scores) / len(scores), 1) if scores else 0.0
    return {
        "artifact_count": len(artifacts),
        "grade_counts": dict(sorted(grade_counts.items())),
        "status_counts": dict(sorted(status_counts.items())),
        "average_score": average,
    }


def write_status(runs_dir: Path, entries: list[dict[str, Any]]) -> None:
    runs_dir.mkdir(parents=True, exist_ok=True)
    status_path = runs_dir / "supercharge-status.md"
    evals_path = runs_dir / "evals.md"
    latest = entries[-1] if entries else {}
    summary = summarize_batch(latest) if latest else {}
    artifacts = latest.get("artifacts") or []
    weak = [
        a
        for a in artifacts
        if isinstance(a, dict) and str(a.get("status")) != "ok"
    ]

    lines = [
        "# Codex Supercharge Feedback Status",
        "",
        f"Generated: {utc_now()}",
        "",
        "Purpose: give Codex sessions, subagents, and automations a compact",
        "handoff for what was evaluated, what is weak, and what should happen next.",
        "",
    ]
    if latest:
        lines.extend(
            [
                "## Latest Batch",
                "",
                f"- Task: {latest.get('task') or ''}",
                f"- Actor: {latest.get('actor') or ''}",
                f"- Action: {latest.get('action') or ''}",
                f"- Timestamp: {latest.get('ts_utc') or ''}",
                f"- Artifacts: {summary.get('artifact_count', 0)}",
                f"- Average score: {summary.get('average_score', 0)}",
                f"- Grades: {summary.get('grade_counts', {})}",
                f"- Status: {summary.get('status_counts', {})}",
                "",
            ]
        )
    if latest.get("commands"):
        lines.extend(["## Commands", ""])
        lines.extend(f"- `{cmd}`" for cmd in latest.get("commands") or [])
        lines.append("")
    if latest.get("notes"):
        lines.extend(["## Notes", ""])
        for note in latest.get("notes") or []:
            lines.append(f"- {note}")
        lines.append("")
    lines.extend(["## Follow-Up Queue", ""])
    if weak:
        for item in weak[:20]:
            findings = "; ".join(str(x) for x in item.get("findings") or [])
            lines.append(
                f"- [{item.get('grade')}] `{item.get('path')}`: {findings or 'review manually'}"
            )
    else:
        lines.append("- No non-ok artifacts in the latest batch.")
    lines.extend(
        [
            "",
            "## Handoff",
            "",
            "- Read this file before starting Codex Supercharge edits.",
            "- Append a new feedback batch after creating, editing, reviewing, or validating pack artifacts.",
            "- Promote repeated findings into deterministic validation or a focused eval case.",
            "- Keep runtime feedback under `.agent-runs/`; it is local/private and excluded from public sync.",
            "",
        ]
    )
    status_path.write_text("\n".join(lines), encoding="utf-8")

    eval_lines = [
        "# Codex Supercharge Eval Cases",
        "",
        f"Generated: {utc_now()}",
        "",
        "Use these as feedback-derived regression candidates. Convert repeated",
        "items into helper fixtures, skill-audit checks, or public-readiness gates.",
        "",
        "## Latest Candidates",
        "",
    ]
    if weak:
        for item in weak[:20]:
            eval_lines.append(f"- `{item.get('path')}` should satisfy: {', '.join(item.get('findings') or [])}")
    else:
        eval_lines.append("- No new regression candidates from the latest batch.")
    eval_lines.append("")
    evals_path.write_text("\n".join(eval_lines), encoding="utf-8")


def cmd_evaluate(args: argparse.Namespace) -> int:
    plugin_root = Path(args.plugin_root).resolve()
    runs_dir = Path(args.runs_dir).resolve() if args.runs_dir else plugin_root / ".agent-runs"
    feedback_file = runs_dir / "supercharge-feedback.jsonl"
    artifact_paths = [Path(p).resolve() for p in args.artifact] if args.artifact else scan_artifacts(plugin_root)
    evaluations = [evaluate_artifact(path, plugin_root) for path in artifact_paths]
    entry: dict[str, Any] = {
        "ts_utc": utc_now(),
        "task": args.task,
        "actor": args.actor,
        "action": args.action,
        "commands": args.command,
        "notes": args.note,
        "plugin_root": str(plugin_root),
        "artifacts": evaluations,
        "summary": summarize_batch({"artifacts": evaluations}),
    }
    write_jsonl(feedback_file, entry)
    entries = read_jsonl(feedback_file)
    write_status(runs_dir, entries)
    summary = entry["summary"]
    print(f"Feedback: {feedback_file}")
    print(f"Status: {runs_dir / 'supercharge-status.md'}")
    print(f"Artifacts: {summary['artifact_count']}")
    print(f"Average score: {summary['average_score']}")
    print(f"Grades: {summary['grade_counts']}")
    below = [a for a in evaluations if int(a.get("score") or 0) < args.fail_under]
    if below:
        print(f"Artifacts below --fail-under {args.fail_under}: {len(below)}", file=sys.stderr)
        return 1
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    runs_dir = Path(args.runs_dir).resolve() if args.runs_dir else Path(".agent-runs").resolve()
    feedback_file = runs_dir / "supercharge-feedback.jsonl"
    entries = read_jsonl(feedback_file)
    if not entries:
        print(f"feedback file not found or empty: {feedback_file}", file=sys.stderr)
        return 2
    write_status(runs_dir, entries)
    print(f"File: {feedback_file}")
    print(f"Total batches: {len(entries)}")
    for entry in entries[-max(args.last, 1) :]:
        summary = entry.get("summary") or summarize_batch(entry)
        print(
            f"- {entry.get('ts_utc')} [{entry.get('action')}] "
            f"{entry.get('task')} avg={summary.get('average_score')} "
            f"grades={summary.get('grade_counts')}"
        )
    print(f"Status: {runs_dir / 'supercharge-status.md'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate Codex Supercharge artifacts and write a closed-loop feedback handoff."
    )
    sub = parser.add_subparsers(dest="command_name", required=True)

    evaluate = sub.add_parser("evaluate", help="Evaluate artifacts and append a feedback batch")
    evaluate.add_argument("--plugin-root", default=str(Path(__file__).resolve().parents[1]))
    evaluate.add_argument("--runs-dir", default="")
    evaluate.add_argument("--task", required=True)
    evaluate.add_argument("--actor", default=os.environ.get("CODEX_ACTOR") or "codex")
    evaluate.add_argument("--action", default="evaluated")
    evaluate.add_argument("--artifact", action="append", default=[])
    evaluate.add_argument("--command", action="append", default=[])
    evaluate.add_argument("--note", action="append", default=[])
    evaluate.add_argument("--fail-under", type=int, default=0)
    evaluate.set_defaults(func=cmd_evaluate)

    report = sub.add_parser("report", help="Summarize the feedback stream")
    report.add_argument("--runs-dir", default="")
    report.add_argument("--last", type=int, default=5)
    report.set_defaults(func=cmd_report)
    return parser


def main(argv: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
