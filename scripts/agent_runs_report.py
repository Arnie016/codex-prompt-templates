#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable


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


def _default_runs_file(cwd: Path) -> Path:
    repo_root = _git_repo_root(cwd)
    base = repo_root if repo_root is not None else cwd
    return base / ".agent-runs" / "runs.jsonl"


def _parse_ts(ts_utc: str) -> datetime | None:
    if not ts_utc:
        return None
    try:
        if ts_utc.endswith("Z"):
            ts_utc = ts_utc[:-1] + "+00:00"
        return datetime.fromisoformat(ts_utc).astimezone(UTC)
    except Exception:
        return None


def _iter_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except Exception:
                continue
            if isinstance(obj, dict):
                yield obj


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Summarize .agent-runs/runs.jsonl")
    parser.add_argument("--file", default="", help="Path to runs.jsonl (default: <repo>/.agent-runs/runs.jsonl)")
    parser.add_argument("--last", type=int, default=25, help="Show last N runs")
    parser.add_argument("--days", type=int, default=7, help="Summary window in days (UTC)")
    args = parser.parse_args(argv)

    runs_file = Path(args.file) if args.file else _default_runs_file(Path.cwd())
    if not runs_file.exists():
        print(f"runs file not found: {runs_file}", file=sys.stderr)
        return 2

    entries = list(_iter_jsonl(runs_file))
    if not entries:
        print("no entries")
        return 0

    now = datetime.now(UTC)
    window_start = now - timedelta(days=max(args.days, 1))

    status_counts = Counter()
    model_counts = Counter()
    day_counts: dict[str, int] = defaultdict(int)
    total_added = 0
    total_removed = 0
    durations: list[float] = []

    for e in entries:
        status_counts[str(e.get("status") or "unknown")] += 1
        model = str(e.get("model") or "").strip() or "unknown"
        model_counts[model] += 1
        ts = _parse_ts(str(e.get("ts_utc") or ""))
        if ts is not None and ts >= window_start:
            day_counts[ts.date().isoformat()] += 1
        gd = e.get("git_diff") or {}
        if isinstance(gd, dict):
            total_added += int(gd.get("lines_added") or 0)
            total_removed += int(gd.get("lines_removed") or 0)
        dur = e.get("duration_s")
        if isinstance(dur, (int, float)):
            durations.append(float(dur))

    print(f"File: {runs_file}")
    print(f"Total runs: {len(entries)}")
    print(f"Status: {dict(status_counts)}")
    print(f"Top models: {dict(model_counts.most_common(5))}")
    print(f"Δ lines (all entries): +{total_added} -{total_removed}")
    if durations:
        avg = sum(durations) / len(durations)
        print(f"Duration avg (s): {avg:.1f} (n={len(durations)})")

    if day_counts:
        print(f"Runs per day (last {args.days}d UTC):")
        for day in sorted(day_counts.keys()):
            print(f"  {day}: {day_counts[day]}")

    # Print the last N entries, newest last (chronological for readability).
    last_n = max(args.last, 0)
    if last_n:
        tail = entries[-last_n:]
        print(f"Last {len(tail)} runs:")
        for e in tail:
            ts = str(e.get("ts_utc") or "")
            status = str(e.get("status") or "")
            model = str(e.get("model") or "").strip() or "unknown"
            task = str(e.get("task") or "").strip()
            gd = e.get("git_diff") or {}
            delta = ""
            if isinstance(gd, dict):
                delta = f" (+{gd.get('lines_added',0)} -{gd.get('lines_removed',0)})"
            print(f"  - {ts} [{status}] {model}: {task}{delta}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

