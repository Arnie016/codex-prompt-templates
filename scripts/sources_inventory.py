#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional


INVENTORY_BEGIN = "<!-- BEGIN SOURCES INVENTORY -->"
INVENTORY_END = "<!-- END SOURCES INVENTORY -->"


@dataclass(frozen=True)
class SourceRepo:
    name: str
    path_display: str
    size_human: str
    remote: str
    repo_slug: str
    head_short: str
    head_commit_iso: str
    license_hint: str


def _run(cmd: list[str], cwd: Optional[str] = None) -> str:
    return subprocess.check_output(cmd, cwd=cwd, stderr=subprocess.DEVNULL, text=True).strip()


def _try_run(cmd: list[str], cwd: Optional[str] = None) -> str:
    try:
        return _run(cmd, cwd=cwd)
    except Exception:
        return ""


def _du_h(path: str) -> str:
    out = _try_run(["du", "-sh", path])
    if not out:
        return ""
    # du output: "<size>\t<path>"
    return out.split("\t", 1)[0].strip()


def _is_git_repo(path: str) -> bool:
    if os.path.isdir(os.path.join(path, ".git")):
        return True
    out = _try_run(["git", "-C", path, "rev-parse", "--is-inside-work-tree"])
    return out.lower() == "true"


def _parse_repo_slug(remote: str) -> str:
    if not remote:
        return ""
    # Support https://github.com/owner/repo(.git) and git@github.com:owner/repo(.git)
    m = re.search(r"github\.com[:/](?P<slug>[^/]+/[^/]+)(?:\.git)?$", remote)
    if m:
        slug = m.group("slug")
        if slug.endswith(".git"):
            slug = slug[: -len(".git")]
        return slug
    return ""


def _license_hint(path: str) -> str:
    candidates = [
        "LICENSE",
        "LICENSE.md",
        "LICENSE.txt",
        "COPYING",
        "COPYING.md",
        "COPYING.txt",
    ]
    for name in candidates:
        p = os.path.join(path, name)
        if os.path.isfile(p):
            return name
    return ""


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return str(path)


def scan_sources(sources_dir: str) -> list[SourceRepo]:
    base = Path(sources_dir)
    if not base.exists() or not base.is_dir():
        raise SystemExit(f"sources dir not found: {sources_dir}")

    repos: list[SourceRepo] = []
    for entry in sorted(base.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_dir():
            continue
        path = str(entry)
        if not _is_git_repo(path):
            continue

        remote = _try_run(["git", "-C", path, "config", "--get", "remote.origin.url"])
        repo_slug = _parse_repo_slug(remote)
        head_short = _try_run(["git", "-C", path, "rev-parse", "--short", "HEAD"])
        head_commit_iso = _try_run(["git", "-C", path, "show", "-s", "--format=%cI", "HEAD"])
        repos.append(
            SourceRepo(
                name=entry.name,
                path_display=_display_path(entry),
                size_human=_du_h(path),
                remote=remote,
                repo_slug=repo_slug,
                head_short=head_short,
                head_commit_iso=head_commit_iso,
                license_hint=_license_hint(path),
            )
        )
    return repos


def render_inventory_md(repos: Iterable[SourceRepo], sources_dir_display: str) -> str:
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    lines: list[str] = []
    lines.append("## Sources inventory (auto-generated)")
    lines.append("")
    lines.append(f"- Scanned (UTC): `{now}`")
    lines.append(f"- Sources dir: `{sources_dir_display}`")
    lines.append("")
    lines.append("| Local path | Remote | Repo | HEAD | Commit (UTC) | Size | License file |")
    lines.append("|---|---|---|---:|---:|---:|---|")
    for r in repos:
        remote = f"`{r.remote}`" if r.remote else ""
        repo = f"`{r.repo_slug}`" if r.repo_slug else ""
        head = f"`{r.head_short}`" if r.head_short else ""
        commit = f"`{r.head_commit_iso}`" if r.head_commit_iso else ""
        size = f"`{r.size_human}`" if r.size_human else ""
        lic = f"`{r.license_hint}`" if r.license_hint else ""
        lines.append(f"| `{r.path_display}` | {remote} | {repo} | {head} | {commit} | {size} | {lic} |")
    lines.append("")
    lines.append(
        "Notes: inventory is metadata-only; do not treat it as a trust signal. "
        "Run `$sandbox-source-intake` and `$mcp-safety-review` before executing code from new repos."
    )
    return "\n".join(lines).rstrip() + "\n"


def splice_between_markers(original: str, replacement_block: str) -> str:
    if INVENTORY_BEGIN not in original or INVENTORY_END not in original:
        raise ValueError(f"missing markers {INVENTORY_BEGIN!r} / {INVENTORY_END!r}")

    pre, rest = original.split(INVENTORY_BEGIN, 1)
    _, post = rest.split(INVENTORY_END, 1)
    return pre + INVENTORY_BEGIN + "\n\n" + replacement_block.rstrip() + "\n\n" + INVENTORY_END + post


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Inventory local sources/ shallow clones (metadata only).")
    ap.add_argument("--sources-dir", default="sources", help="Sources directory (default: ./sources).")
    ap.add_argument(
        "--ref-file",
        default="plugins/codex-supercharge/references/source-repos.md",
        help="Reference markdown file to update between markers.",
    )
    ap.add_argument("--write", action="store_true", help="Update ref-file in-place instead of printing.")
    args = ap.parse_args(argv)

    sources_dir_display = _display_path(Path(args.sources_dir))
    repos = scan_sources(args.sources_dir)
    block = render_inventory_md(repos, sources_dir_display)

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
