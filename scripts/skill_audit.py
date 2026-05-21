#!/usr/bin/env python3
"""Semantic audit for Codex skill packs.

The shell wrapper keeps the historical `skill_audit.sh <skills-dir>` interface,
while this script handles folded YAML descriptions and quality checks that are
awkward to express safely in shell.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


GENERATED_RE = re.compile(
    r"^auto-skill-(research|build|review|audit|ops|safety|trend)-"
    r"[a-z0-9]+(?:-[a-z0-9]+){1,4}$"
)

RISK_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"curl\s+[^`\n|]*\|\s*(sh|bash)\b", re.I), "curl-piped shell"),
    (re.compile(r"\brm\s+-rf\b", re.I), "recursive force delete"),
    (re.compile(r"\bgit\s+reset\s+--hard\b", re.I), "destructive git reset"),
    (re.compile(r"\bgit\s+checkout\s+--\b", re.I), "destructive git checkout"),
    (re.compile(r"\bdocker\s+run\b.*\b--privileged\b", re.I), "privileged docker run"),
    (re.compile(r"\b(npm|pnpm|yarn)\s+(i|install)\b", re.I), "package install command"),
    (re.compile(r"\b(pip|pip3|uv\s+pip)\s+install\b", re.I), "python package install command"),
)


@dataclass(frozen=True)
class Finding:
    priority: str
    skill: str
    message: str
    file: Path


@dataclass(frozen=True)
class SkillDoc:
    path: Path
    name: str
    description: str
    body: str
    line_count: int
    frontmatter_ok: bool


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit Codex SKILL.md files.")
    parser.add_argument("root", nargs="?", default="skills", help="Skill root to audit")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit nonzero for any P2/P3 finding, not only P1 metadata failures.",
    )
    parser.add_argument(
        "--max-lines",
        type=int,
        default=120,
        help="Warn when a skill exceeds this line count without references.",
    )
    return parser.parse_args()


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, bool]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, False

    end = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = index
            break
    if end is None:
        return {}, text, False

    data: dict[str, str] = {}
    block = lines[1:end]
    body = "\n".join(lines[end + 1 :])
    index = 0

    while index < len(block):
        line = block[index]
        match = re.match(r"^([A-Za-z0-9_-]+):(?:\s*(.*))?$", line)
        if not match:
            index += 1
            continue

        key = match.group(1)
        value = (match.group(2) or "").strip()
        if value.startswith((">", "|")):
            folded = value.startswith(">")
            pieces: list[str] = []
            index += 1
            while index < len(block):
                candidate = block[index]
                if re.match(r"^[A-Za-z0-9_-]+:", candidate):
                    break
                if candidate.startswith("  "):
                    pieces.append(candidate[2:])
                elif candidate.strip() == "":
                    pieces.append("")
                else:
                    pieces.append(candidate.strip())
                index += 1
            if folded:
                data[key] = " ".join(piece.strip() for piece in pieces if piece.strip())
            else:
                data[key] = "\n".join(pieces).strip()
            continue

        data[key] = value.strip("\"'")
        index += 1

    return data, body, True


def strip_fenced_blocks(text: str) -> str:
    output: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            output.append(line)
    return "\n".join(output)


def discover_skills(root: Path) -> list[SkillDoc]:
    docs: list[SkillDoc] = []
    for path in sorted(root.rglob("SKILL.md")):
        text = path.read_text(encoding="utf-8")
        meta, body, frontmatter_ok = parse_frontmatter(text)
        docs.append(
            SkillDoc(
                path=path,
                name=meta.get("name", ""),
                description=meta.get("description", ""),
                body=body,
                line_count=len(text.splitlines()),
                frontmatter_ok=frontmatter_ok,
            )
        )
    return docs


def skill_dirs_missing_skill_md(root: Path, docs: list[SkillDoc]) -> list[Path]:
    doc_dirs = {doc.path.parent.resolve() for doc in docs}
    missing: list[Path] = []
    for path in sorted(p for p in root.iterdir() if p.is_dir()):
        if path.resolve() not in doc_dirs:
            missing.append(path)
    return missing


def has_trigger_language(description: str, body: str) -> bool:
    combined = f"{description}\n{body}".lower()
    return bool(
        re.search(
            r"\b(use when|use for|use before|use after|use this|when the user|"
            r"when tasks|when work|trigger phrases?)\b|\btriggers?:",
            combined,
        )
    )


def has_skip_language(description: str, body: str) -> bool:
    combined = f"{description}\n{strip_fenced_blocks(body)}".lower()
    return bool(re.search(r"\b(skip|do not|avoid|instead|not when|use .* instead)\b", combined))


def has_validation(body: str) -> bool:
    unfenced = strip_fenced_blocks(body)
    return bool(re.search(r"(?im)^##\s+validation\b|^validation:", unfenced))


def has_reference_pointer(body: str) -> bool:
    unfenced = strip_fenced_blocks(body)
    return "references/" in body or bool(re.search(r"(?im)^##\s+references\b", unfenced))


def headings(body: str) -> list[str]:
    return re.findall(r"(?im)^##\s+(.+?)\s*$", strip_fenced_blocks(body))


def guarded_context(lines: list[str], line_index: int) -> bool:
    context = " ".join(lines[max(0, line_index - 2) : line_index + 1]).lower()
    return any(marker in context for marker in ("do not", "never", "avoid", "red flag", "risky"))


def audit_skill(doc: SkillDoc, max_lines: int) -> list[Finding]:
    skill = doc.name or doc.path.parent.name
    findings: list[Finding] = []
    unfenced = strip_fenced_blocks(doc.body)

    if not doc.frontmatter_ok:
        findings.append(Finding("P1", skill, "Missing or malformed frontmatter fences.", doc.path))
    if not doc.name:
        findings.append(Finding("P1", skill, "Missing frontmatter name.", doc.path))
    elif doc.name != doc.path.parent.name:
        findings.append(
            Finding(
                "P2",
                skill,
                f"Frontmatter name `{doc.name}` differs from folder `{doc.path.parent.name}`.",
                doc.path,
            )
        )
    if not doc.description:
        findings.append(Finding("P1", skill, "Missing frontmatter description.", doc.path))
    elif len(doc.description) < 40:
        findings.append(Finding("P2", skill, "Description is too short to route reliably.", doc.path))

    if doc.description and not has_trigger_language(doc.description, doc.body):
        findings.append(Finding("P2", skill, "Description/body lacks explicit trigger language.", doc.path))
    if not has_skip_language(doc.description, doc.body):
        findings.append(Finding("P3", skill, "Missing explicit skip condition or boundary.", doc.path))
    if not has_validation(doc.body):
        findings.append(Finding("P2", skill, "Missing validation instructions.", doc.path))

    if doc.name.startswith("auto-skill-"):
        if not GENERATED_RE.match(doc.name):
            findings.append(Finding("P2", skill, "Generated skill name does not match automation regex.", doc.path))
        if "Generated by: Codex Supercharge maintenance automation." not in unfenced:
            findings.append(Finding("P2", skill, "Generated skill missing automation provenance line.", doc.path))

    if doc.line_count > 220:
        findings.append(Finding("P2", skill, "Skill body is very long; move details to references.", doc.path))
    elif doc.line_count > max_lines and not has_reference_pointer(doc.body):
        findings.append(
            Finding("P3", skill, f"Skill is {doc.line_count} lines without a reference pointer.", doc.path)
        )

    seen_headings: set[str] = set()
    for heading in headings(doc.body):
        key = heading.strip().lower()
        if key in seen_headings:
            findings.append(Finding("P3", skill, f"Duplicate heading `{heading}`.", doc.path))
        seen_headings.add(key)

    lines = doc.body.splitlines()
    for line_index, line in enumerate(lines):
        for pattern, label in RISK_PATTERNS:
            if pattern.search(line) and not guarded_context(lines, line_index):
                findings.append(
                    Finding("P2", skill, f"Risky command mention without nearby guard: {label}.", doc.path)
                )

    return findings


def compact(text: str, limit: int = 120) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "..."


def print_report(root: Path, docs: list[SkillDoc], findings: list[Finding]) -> None:
    counts = {"P1": 0, "P2": 0, "P3": 0}
    for finding in findings:
        counts[finding.priority] = counts.get(finding.priority, 0) + 1

    print("# Skill Audit")
    print()
    print(f"Root: {root}")
    print(f"Skills: {len(docs)}")
    print(f"Findings: P1={counts['P1']} P2={counts['P2']} P3={counts['P3']}")
    print("Exit: nonzero only for P1 findings unless --strict is used")
    print()

    print("## Findings")
    if findings:
        for finding in sorted(findings, key=lambda item: (item.priority, item.skill, item.message)):
            print(f"- [{finding.priority}] {finding.skill}: {finding.message} ({finding.file})")
    else:
        print("- None")
    print()

    print("## Skills")
    print("| Skill | Lines | Description |")
    print("|---|---:|---|")
    for doc in docs:
        name = doc.name or "MISSING_NAME"
        description = compact(doc.description or "MISSING_DESCRIPTION")
        print(f"| `{name}` | {doc.line_count} | {description} |")


def main() -> int:
    args = parse_args()
    root = Path(args.root)
    if not root.is_dir():
        print(f"skill_audit.py: skills root not found: {root}", file=sys.stderr)
        return 2

    docs = discover_skills(root)
    findings: list[Finding] = []
    for path in skill_dirs_missing_skill_md(root, docs):
        findings.append(
            Finding("P1", path.name, "Skill directory is missing SKILL.md.", path / "SKILL.md")
        )
    for doc in docs:
        findings.extend(audit_skill(doc, args.max_lines))

    print_report(root, docs, findings)
    has_p1 = any(finding.priority == "P1" for finding in findings)
    if has_p1 or (args.strict and findings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
