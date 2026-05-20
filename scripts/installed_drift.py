#!/usr/bin/env python3
"""Audit installed Codex Supercharge skill payload drift.

The installer copies each plugin skill plus shared `references/` and `scripts/`
into every installed skill directory. A `SKILL.md` diff alone can miss stale
reference docs or helper scripts, so this helper compares the full copied
payload with the same path normalization the installer applies.
"""

from __future__ import annotations

import argparse
import filecmp
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path


IGNORE_DIRS = {".git", "__pycache__"}
IGNORE_FILES = {".DS_Store"}
IGNORE_SUFFIXES = {".pyc", ".pyo"}


@dataclass(frozen=True)
class Finding:
    kind: str
    skill: str
    path: str


def default_plugin_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_installed_dir() -> Path:
    env_dir = os.environ.get("CODEX_SKILLS_DIR")
    if env_dir:
        return Path(env_dir)
    home = os.environ.get("HOME")
    if not home:
        raise SystemExit("Set HOME or CODEX_SKILLS_DIR before auditing installed drift.")
    return Path(home) / ".codex" / "skills"


def normalize_text(text: str) -> str:
    text = re.sub(r"\.\./\.\./references/", "references/", text)
    text = re.sub(r"plugins/codex-supercharge/(scripts|references)/", r"\1/", text)
    return text


def should_ignore(path: Path) -> bool:
    if any(part in IGNORE_DIRS for part in path.parts):
        return True
    if path.name in IGNORE_FILES:
        return True
    return path.suffix in IGNORE_SUFFIXES


def relative_files(root: Path) -> set[Path]:
    if not root.exists():
        return set()
    files: set[Path] = set()
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if should_ignore(rel):
            continue
        if path.is_file():
            files.add(rel)
    return files


def compare_text_file(src: Path, dst: Path) -> bool:
    try:
        return normalize_text(src.read_text(encoding="utf-8")) == normalize_text(
            dst.read_text(encoding="utf-8")
        )
    except UnicodeDecodeError:
        return filecmp.cmp(src, dst, shallow=False)


def compare_tree(
    findings: list[Finding],
    skill: str,
    src_root: Path,
    dst_root: Path,
    label: str,
    normalize_markdown: bool,
) -> None:
    src_files = relative_files(src_root)
    dst_files = relative_files(dst_root)

    for rel in sorted(src_files - dst_files):
        findings.append(Finding("MISSING", skill, f"{label}/{rel}"))
    for rel in sorted(dst_files - src_files):
        findings.append(Finding("EXTRA", skill, f"{label}/{rel}"))

    for rel in sorted(src_files & dst_files):
        src = src_root / rel
        dst = dst_root / rel
        if normalize_markdown and rel.suffix == ".md":
            same = compare_text_file(src, dst)
        else:
            same = filecmp.cmp(src, dst, shallow=False)
        if not same:
            findings.append(Finding("DIFF", skill, f"{label}/{rel}"))


def audit(plugin_root: Path, installed_dir: Path) -> list[Finding]:
    skills_dir = plugin_root / "skills"
    references_dir = plugin_root / "references"
    scripts_dir = plugin_root / "scripts"
    findings: list[Finding] = []

    if not skills_dir.is_dir():
        raise SystemExit(f"skills dir not found: {skills_dir}")

    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        skill = skill_dir.name
        installed_skill_dir = installed_dir / skill
        if not installed_skill_dir.is_dir():
            findings.append(Finding("MISSING", skill, "."))
            continue

        src_skill = skill_dir / "SKILL.md"
        dst_skill = installed_skill_dir / "SKILL.md"
        if not dst_skill.is_file():
            findings.append(Finding("MISSING", skill, "SKILL.md"))
        elif not compare_text_file(src_skill, dst_skill):
            findings.append(Finding("DIFF", skill, "SKILL.md"))

        compare_tree(
            findings,
            skill,
            references_dir,
            installed_skill_dir / "references",
            "references",
            normalize_markdown=True,
        )
        compare_tree(
            findings,
            skill,
            scripts_dir,
            installed_skill_dir / "scripts",
            "scripts",
            normalize_markdown=False,
        )

    return findings


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Audit installed Codex Supercharge payload drift.")
    ap.add_argument(
        "--plugin-root",
        default=str(default_plugin_root()),
        help="Codex Supercharge plugin root (default: parent of this script).",
    )
    ap.add_argument(
        "--installed-dir",
        default=str(default_installed_dir()),
        help="Installed skills directory (default: CODEX_SKILLS_DIR or ~/.codex/skills).",
    )
    args = ap.parse_args(argv)

    plugin_root = Path(args.plugin_root)
    installed_dir = Path(args.installed_dir)
    findings = audit(plugin_root, installed_dir)

    if not findings:
        print("No installed payload drift.")
        return 0

    print("# Installed Payload Drift")
    print("")
    print(f"Plugin root: {plugin_root}")
    print(f"Installed dir: {installed_dir}")
    print("")
    for finding in findings:
        print(f"- {finding.kind}: {finding.skill}: {finding.path}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
