#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


REQUIRED_FIELDS = ("name", "title", "summary", "tags", "plugins", "safety")
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*[A-Za-z0-9_./+=-]{12,}"),
)


@dataclass(frozen=True)
class Template:
    path: Path
    fields: dict[str, str]
    body: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Catalog and validate Codex prompt templates.")
    parser.add_argument(
        "--templates-dir",
        default="prompt-templates",
        help="Template directory (default: prompt-templates).",
    )
    parser.add_argument("--validate", action="store_true", help="Validate all templates.")
    parser.add_argument("--table", action="store_true", help="Print markdown catalog table.")
    return parser.parse_args()


def parse_template(path: Path) -> Template:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("missing frontmatter block")
    try:
        _, frontmatter, body = text.split("---", 2)
    except ValueError as exc:
        raise ValueError("unterminated frontmatter block") from exc

    fields: dict[str, str] = {}
    for raw_line in frontmatter.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {raw_line}")
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return Template(path=path, fields=fields, body=body.strip())


def templates(templates_dir: Path) -> list[Template]:
    if not templates_dir.is_dir():
        raise SystemExit(f"template dir not found: {templates_dir}")
    rows: list[Template] = []
    for path in sorted(templates_dir.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        rows.append(parse_template(path))
    return rows


def validate_template(template: Template) -> list[str]:
    findings: list[str] = []
    fields = template.fields
    for field in REQUIRED_FIELDS:
        if not fields.get(field):
            findings.append(f"missing `{field}` frontmatter")

    expected_name = template.path.stem
    if fields.get("name") and fields["name"] != expected_name:
        findings.append(f"`name` should match filename stem `{expected_name}`")

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", fields.get("name", "")):
        findings.append("`name` must be lower kebab-case")

    body = template.body
    for required_heading in ("## Use When", "## Copy/Paste Prompt"):
        if required_heading not in body:
            findings.append(f"missing `{required_heading}` section")

    if "```text" not in body:
        findings.append("missing fenced text prompt")

    if "Return:" not in body:
        findings.append("prompt should specify return/output shape")

    for pattern in SECRET_PATTERNS:
        if pattern.search(body) or pattern.search("\n".join(fields.values())):
            findings.append("possible inline secret detected")
            break

    return findings


def print_table(rows: list[Template]) -> None:
    print("| Template | Summary | Tags |")
    print("|---|---|---|")
    for row in rows:
        title = row.fields.get("title", row.path.stem)
        summary = row.fields.get("summary", "")
        tags = row.fields.get("tags", "")
        print(f"| [{title}]({row.path.as_posix()}) | {summary} | `{tags}` |")


def main() -> int:
    args = parse_args()
    try:
        rows = templates(Path(args.templates_dir))
    except ValueError as exc:
        print(f"prompt_template_catalog.py: {exc}", file=sys.stderr)
        return 1

    if args.table or not args.validate:
        print_table(rows)

    if args.validate:
        total = 0
        for row in rows:
            try:
                findings = validate_template(row)
            except Exception as exc:  # noqa: BLE001 - report validation context.
                findings = [str(exc)]
            for finding in findings:
                total += 1
                print(f"- {row.path}: {finding}", file=sys.stderr)
        if total:
            print(f"Prompt template validation failed: {total} finding(s)", file=sys.stderr)
            return 1
        print(f"Prompt template validation passed: {len(rows)} template(s)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
