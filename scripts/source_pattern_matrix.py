#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


MATRIX_BEGIN = "<!-- BEGIN SOURCE PATTERN MATRIX -->"
MATRIX_END = "<!-- END SOURCE PATTERN MATRIX -->"

MAX_BYTES_PER_FILE = 160_000


@dataclass(frozen=True)
class PatternRule:
    label: str
    route: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class RiskRule:
    label: str
    pattern: re.Pattern[str]


@dataclass
class SourcePattern:
    name: str
    top_families: list[str]
    route: str
    risk_notes: list[str]
    evidence_files: list[str]


PATTERN_RULES: tuple[PatternRule, ...] = (
    PatternRule(
        "context graph",
        "$codebase-graph-scout",
        ("code graph", "graphrag", "dependency graph", "semantic search", "codebase", "blast radius", "preflight"),
    ),
    PatternRule(
        "memory/wiki",
        "$repo-to-wiki",
        ("wiki", "memory", "markdown", "citation", "cross-reference", "vault", "reindex", "fts5"),
    ),
    PatternRule(
        "api tool surface",
        "$openapi-to-mcp-skill",
        ("openapi", "swagger", "operationid", "api specification", "api spec", "tool surface"),
    ),
    PatternRule(
        "mcp/tools",
        "$mcp-safety-review",
        ("mcp", "model context protocol", "tool server", "tool call", "oauth", "conformance"),
    ),
    PatternRule(
        "agent reliability",
        "$auto-skill-build-agent-reliability-loop",
        ("eval", "trace", "guardrail", "gateway", "simulation", "observability", "shadow", "canary"),
    ),
    PatternRule(
        "experiment loop",
        "$experiment-loop-runner",
        ("experiment", "monitor", "reflect", "hypothesis", "training", "worker", "stop condition", "no-progress"),
    ),
    PatternRule(
        "skill pack",
        "$auto-skill-safety-external-skill-intake",
        (
            "skill pack",
            "agent skill",
            "local skill",
            "codex local skills",
            "skill installer",
            "skill manifest",
            "skill.md",
            "slash command",
            "slash commands",
            "prompt catalog",
            "prompt catalogue",
            "prompt pack",
            "plugin install",
            "plugin marketplace",
            "skills/",
        ),
    ),
    PatternRule(
        "cost/token",
        "$model-cost-router",
        ("token", "cost", "cache", "caching", "compaction", "budget", "minimal tool", "zero-cost"),
    ),
    PatternRule(
        "ui design system",
        "$open-design-ui-library",
        ("design system", "design template", "component library", "craft", "figma", "visual regression"),
    ),
    PatternRule(
        "ops control plane",
        "$workflow-launchpad",
        ("control plane", "lifecycle", "status", "logs", "namespace", "pr-duty", "queue"),
    ),
)

RISK_RULES: tuple[RiskRule, ...] = (
    RiskRule("binary/zip install", re.compile(r"\b(raw/refs|\.zip|download.*setup|double-click)\b", re.I)),
    RiskRule("package install", re.compile(r"\b(npm|pnpm|yarn|pip|pip3|uv\s+pip)\s+(i|install)\b", re.I)),
    RiskRule("hook/plugin install", re.compile(r"\b(\.git/hooks|hook|slash command|plugin install|install.*skills?)\b", re.I)),
    RiskRule("credential config", re.compile(r"\b(api[_-]?key|auth[_-]?token|oauth|credential|secret)\b", re.I)),
    RiskRule("shell/process control", re.compile(r"\b(shell|subprocess|process died|run command|docker run|tmux)\b", re.I)),
)


def read_evidence_files(repo: Path) -> dict[str, str]:
    candidates: list[Path] = []
    direct_names = {
        "readme.md",
        "agents.md",
        "package.json",
        "pyproject.toml",
        "cargo.toml",
        "go.mod",
        "dockerfile",
        "docker-compose.yml",
        "compose.yaml",
    }

    for child in sorted(repo.iterdir(), key=lambda p: p.name.lower()):
        if child.is_file() and child.name.lower() in direct_names:
            candidates.append(child)

    docs = repo / "docs"
    if docs.is_dir():
        for path in sorted(docs.rglob("*.md"), key=lambda p: str(p).lower())[:20]:
            if path.is_file():
                candidates.append(path)

    seen: set[Path] = set()
    evidence: dict[str, str] = {}
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = str(path.relative_to(repo))
        evidence[rel] = text[:MAX_BYTES_PER_FILE]
    return evidence


def score_patterns(text: str) -> Counter[str]:
    scores: Counter[str] = Counter()
    lowered = text.lower()
    for rule in PATTERN_RULES:
        for keyword in rule.keywords:
            if keyword in lowered:
                scores[rule.label] += 1
    return scores


def risk_notes(text: str) -> list[str]:
    notes: list[str] = []
    for rule in RISK_RULES:
        if rule.pattern.search(text):
            notes.append(rule.label)
    return notes


def route_for(family: str) -> str:
    for rule in PATTERN_RULES:
        if rule.label == family:
            return rule.route
    return "$repo-intelligence-brief"


def display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return str(path)


def scan_sources(sources_dir: Path) -> list[SourcePattern]:
    if not sources_dir.is_dir():
        raise SystemExit(f"sources dir not found: {sources_dir}")

    rows: list[SourcePattern] = []
    for repo in sorted((p for p in sources_dir.iterdir() if p.is_dir()), key=lambda p: p.name.lower()):
        evidence = read_evidence_files(repo)
        combined = "\n".join(evidence.values())
        scores = score_patterns(combined)
        families = [name for name, _ in scores.most_common(3)]
        if not families:
            families = ["needs brief"]
        rows.append(
            SourcePattern(
                name=repo.name,
                top_families=families,
                route=route_for(families[0]),
                risk_notes=risk_notes(combined)[:4],
                evidence_files=list(evidence.keys())[:8],
            )
        )
    return rows


def render_matrix(rows: list[SourcePattern], sources_dir: Path) -> str:
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    family_counts: Counter[str] = Counter()
    for row in rows:
        for family in row.top_families:
            family_counts[family] += 1

    lines: list[str] = []
    lines.append("# Source Pattern Matrix")
    lines.append("")
    lines.append(f"- Scanned (UTC): `{now}`")
    lines.append(f"- Sources dir: `{display_path(sources_dir)}`")
    lines.append("- Method: bounded scan of README, AGENTS, manifests, and top-level docs; no source code executed.")
    lines.append("")
    lines.append("| Source | Top pattern families | First route | Risk notes | Evidence files |")
    lines.append("|---|---|---|---|---|")
    for row in rows:
        families = ", ".join(f"`{item}`" for item in row.top_families)
        risk = ", ".join(f"`{item}`" for item in row.risk_notes) if row.risk_notes else "`none found in bounded scan`"
        evidence = ", ".join(f"`{item}`" for item in row.evidence_files) if row.evidence_files else "`none`"
        lines.append(f"| `{row.name}` | {families} | `{row.route}` | {risk} | {evidence} |")

    lines.append("")
    lines.append("## Family Counts")
    lines.append("")
    lines.append("| Family | Sources matched |")
    lines.append("|---|---:|")
    for family, count in family_counts.most_common():
        lines.append(f"| `{family}` | {count} |")

    lines.append("")
    lines.append("## Use")
    lines.append("")
    lines.append("- Treat this as a triage map, not a trust signal or popularity claim.")
    lines.append("- Run `$sandbox-source-intake` and `$mcp-safety-review` before executing fresh repo code.")
    lines.append("- Use `$repo-intelligence-brief` for one repo, this matrix for cross-repo pattern clustering, and `$skill-pack-factory` only after clusters are non-overlapping.")
    return "\n".join(lines).rstrip() + "\n"


def splice_between_markers(original: str, replacement_block: str) -> str:
    if MATRIX_BEGIN not in original or MATRIX_END not in original:
        raise ValueError(f"missing markers {MATRIX_BEGIN!r} / {MATRIX_END!r}")
    pre, rest = original.split(MATRIX_BEGIN, 1)
    _, post = rest.split(MATRIX_END, 1)
    return pre + MATRIX_BEGIN + "\n\n" + replacement_block.rstrip() + "\n\n" + MATRIX_END + post


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build a semantic pattern matrix for local source clones.")
    parser.add_argument("--sources-dir", default="sources", help="Sources directory (default: ./sources).")
    parser.add_argument(
        "--ref-file",
        default="plugins/codex-supercharge/references/source-pattern-synthesis.md",
        help="Reference markdown file to update between matrix markers.",
    )
    parser.add_argument("--write", action="store_true", help="Update ref-file in-place instead of printing.")
    args = parser.parse_args(argv)

    sources_dir = Path(args.sources_dir)
    rows = scan_sources(sources_dir)
    block = render_matrix(rows, sources_dir)

    if not args.write:
        sys.stdout.write(block)
        return 0

    ref_path = Path(args.ref_file)
    text = ref_path.read_text(encoding="utf-8")
    updated = splice_between_markers(text, block)
    if updated != text:
        ref_path.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
