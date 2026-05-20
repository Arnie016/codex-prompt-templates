#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _run(cmd: list[str]) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return proc.returncode, proc.stdout.strip()
    except Exception:
        return 1, ""


def _git_repo_root(cwd: Path) -> Path | None:
    code, out = _run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"])
    if code != 0 or not out:
        return None
    return Path(out)


def _git_branch(repo_root: Path) -> str | None:
    code, out = _run(["git", "-C", str(repo_root), "rev-parse", "--abbrev-ref", "HEAD"])
    if code != 0 or not out:
        return None
    return out


def _git_head_sha(repo_root: Path) -> str | None:
    code, out = _run(["git", "-C", str(repo_root), "rev-parse", "HEAD"])
    if code != 0 or not out:
        return None
    return out


@dataclass(frozen=True)
class GitDiffStats:
    files_changed: int
    lines_added: int
    lines_removed: int


def _parse_numstat(output: str) -> GitDiffStats:
    files_changed = 0
    lines_added = 0
    lines_removed = 0
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        a, d = parts[0], parts[1]
        if a == "-" or d == "-":
            continue
        try:
            ai = int(a)
            di = int(d)
        except ValueError:
            continue
        files_changed += 1
        lines_added += ai
        lines_removed += di
    return GitDiffStats(files_changed=files_changed, lines_added=lines_added, lines_removed=lines_removed)


def _git_diff_stats(repo_root: Path) -> dict[str, int] | None:
    # Working tree + staged (sum both) vs HEAD.
    code_wt, out_wt = _run(["git", "-C", str(repo_root), "diff", "--numstat"])
    code_st, out_st = _run(["git", "-C", str(repo_root), "diff", "--cached", "--numstat"])
    if code_wt != 0 and code_st != 0:
        return None

    wt = _parse_numstat(out_wt or "")
    st = _parse_numstat(out_st or "")
    return {
        "files_changed": wt.files_changed + st.files_changed,
        "lines_added": wt.lines_added + st.lines_added,
        "lines_removed": wt.lines_removed + st.lines_removed,
    }


def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _parse_commands(values: list[str]) -> list[str]:
    out: list[str] = []
    for v in values:
        v = v.strip()
        if not v:
            continue
        out.append(v)
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Append a Codex/agent run entry to .agent-runs/runs.jsonl")
    parser.add_argument("--task", required=True, help="Short task description")
    parser.add_argument("--model", default=os.environ.get("CODEX_MODEL") or "", help="Model id/name (optional)")
    parser.add_argument(
        "--status",
        default="ok",
        choices=["ok", "partial", "fail", "skip"],
        help="Outcome status",
    )
    parser.add_argument("--notes", default="", help="One-line notes (optional)")
    parser.add_argument("--duration-s", type=float, default=None, help="Elapsed time in seconds (optional)")
    parser.add_argument("--command", action="append", default=[], help="Command executed (repeatable)")
    parser.add_argument(
        "--runs-dir",
        default="",
        help="Override .agent-runs directory (defaults to <repo>/.agent-runs or <cwd>/.agent-runs)",
    )
    args = parser.parse_args(argv)

    cwd = Path.cwd()
    repo_root = _git_repo_root(cwd)
    base_dir = repo_root if repo_root is not None else cwd
    runs_dir = Path(args.runs_dir) if args.runs_dir else base_dir / ".agent-runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    runs_file = runs_dir / "runs.jsonl"

    entry: dict[str, Any] = {
        "ts_utc": _utc_now_iso(),
        "task": args.task,
        "model": args.model,
        "status": args.status,
        "notes": args.notes,
        "cwd": str(cwd),
        "repo_root": str(repo_root) if repo_root is not None else "",
        "branch": _git_branch(repo_root) if repo_root is not None else "",
        "head_sha": _git_head_sha(repo_root) if repo_root is not None else "",
        "git_diff": _git_diff_stats(repo_root) if repo_root is not None else None,
        "commands": _parse_commands(args.command),
    }
    if args.duration_s is not None:
        entry["duration_s"] = args.duration_s

    # Keep JSON compact and append-only (safe for grep/jq).
    line = json.dumps(entry, ensure_ascii=False, separators=(",", ":"))
    with runs_file.open("a", encoding="utf-8") as f:
        f.write(line + "\n")

    print(str(runs_file))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

