#!/usr/bin/env python3
"""Refresh dated GitHub visibility evidence in github-discovery-radar.md."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


HEADER_RE = re.compile(
    r"Last reviewed: .+? Candidate public repo URL rechecked\n[^\n]+\.",
    re.MULTILINE,
)


def utc_now() -> str:
    return (
        dt.datetime.now(dt.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def github_repo_from_url(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    match = re.search(
        r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
        value,
    )
    if not match:
        return ""
    repo = match.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    return f"{match.group(1)}/{repo}".lower()


def repo_from_manifest(plugin_root: Path) -> str:
    manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for value in (
        manifest.get("repository"),
        manifest.get("homepage"),
        manifest.get("interface", {}).get("websiteURL"),
    ):
        repo = github_repo_from_url(value)
        if repo:
            return repo
    raise SystemExit(f"No GitHub repository URL found in {manifest_path}")


def load_fixture(path: Path, status: int) -> tuple[int, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "body" in payload and "status" in payload:
        fixture_status = int(payload["status"])
        body = payload["body"]
        return fixture_status, body if isinstance(body, dict) else {}
    return status, payload if isinstance(payload, dict) else {}


def fetch_repo(repo: str, api_json: str, api_status: int) -> tuple[int, dict[str, Any]]:
    if api_json:
        return load_fixture(Path(api_json), api_status)

    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "codex-supercharge-github-discovery-refresh",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"message": raw.strip()}
        return exc.code, payload
    except urllib.error.URLError as exc:
        return 0, {"message": str(exc)}


def ls_remote(
    repo: str,
    fixture_exit_code: int | None,
    fixture_output: str,
) -> tuple[int, str]:
    if fixture_exit_code is not None:
        return fixture_exit_code, fixture_output

    url = f"https://github.com/{repo}.git"
    result = subprocess.run(
        ["git", "ls-remote", "--exit-code", url, "HEAD"],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=25,
    )
    return result.returncode, result.stdout.strip()


def render_row(
    *,
    repo: str,
    api_status: int,
    payload: dict[str, Any],
    git_exit_code: int,
    checked_at: str,
) -> str:
    date = checked_at[:10]
    git_url = f"https://github.com/{repo}.git"
    git_check = f"`git ls-remote {git_url} HEAD`"

    if api_status == 200 and payload.get("full_name"):
        stars = payload.get("stargazers_count", "unknown")
        forks = payload.get("forks_count", "unknown")
        created = payload.get("created_at", "unknown")
        updated = payload.get("updated_at", "unknown")
        pushed = payload.get("pushed_at", "unknown")
        license_info = payload.get("license") or {}
        license_name = license_info.get("spdx_id") or license_info.get("name") or "unknown"
        git_note = "succeeded" if git_exit_code == 0 else f"failed with exit code {git_exit_code}"
        evidence = (
            f"API returned `{payload['full_name']}`, {stars} stars, {forks} forks, "
            f"license `{license_name}`, created `{created}`, updated `{updated}`, "
            f"pushed `{pushed}`; {git_check} {git_note} at {checked_at}."
        )
        decision = (
            "Verified: the candidate public URL is visible through the GitHub API"
            " and should be checked with `make public-readiness` before release."
        )
    elif api_status == 404:
        git_note = (
            "also reported repository not found"
            if git_exit_code != 0
            else "unexpectedly succeeded"
        )
        evidence = (
            f"Returned HTTP 404 on {date} UTC; {git_check} {git_note} at "
            f"{checked_at}."
        )
        decision = (
            "Verified: the candidate public URL was not visible through "
            "unauthenticated GitHub API or Git remote lookup at review time; "
            "do not publish live clone instructions, release metadata URLs, "
            "or claim public stars, forks, installs, or topic presence yet."
        )
    elif api_status == 0:
        message = payload.get("message", "request failed")
        evidence = (
            f"GitHub API request failed on {date} UTC with `{message}`; "
            f"{git_check} exit code {git_exit_code} at {checked_at}."
        )
        decision = (
            "Unverified: network/API evidence was unavailable; do not use fresh "
            "public-discovery, star, fork, or topic claims."
        )
    else:
        evidence = (
            f"Returned HTTP {api_status} on {date} UTC; {git_check} exit code "
            f"{git_exit_code} at {checked_at}."
        )
        decision = (
            "Unverified: GitHub did not return a usable repository payload; "
            "refresh evidence before public release or trend claims."
        )

    return f"| GitHub API `repos/{repo}` | {evidence} | {decision} |"


def replace_radar(text: str, repo: str, row: str, checked_at: str) -> str:
    date = checked_at[:10]
    header = (
        f"Last reviewed: {date} UTC. Candidate public repo URL rechecked\n"
        f"{checked_at}."
    )
    text, header_count = HEADER_RE.subn(header, text, count=1)
    if header_count != 1:
        raise ValueError("Could not replace github-discovery-radar review header")

    row_re = re.compile(
        rf"^\| GitHub API `repos/{re.escape(repo)}` \|.*\|$",
        re.MULTILINE,
    )
    text, row_count = row_re.subn(row, text, count=1)
    if row_count != 1:
        raise ValueError(f"Could not replace GitHub API row for repos/{repo}")
    return text


def parse_args(argv: list[str]) -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Refresh the exact public repo evidence in github-discovery-radar.md."
    )
    parser.add_argument("--plugin-root", default=str(default_root))
    parser.add_argument("--repo", help="GitHub owner/repo. Defaults to plugin manifest repository URL.")
    parser.add_argument("--checked-at", default=utc_now())
    parser.add_argument("--write", action="store_true", help="Update the radar file in place.")
    parser.add_argument("--api-json", default="", help="Fixture JSON for helper tests.")
    parser.add_argument("--api-status", type=int, default=200, help="Status for --api-json fixtures.")
    parser.add_argument("--ls-remote-exit-code", type=int, default=None)
    parser.add_argument("--ls-remote-output", default="")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    plugin_root = Path(args.plugin_root)
    repo = (args.repo or repo_from_manifest(plugin_root)).strip().lower()
    api_status, payload = fetch_repo(repo, args.api_json, args.api_status)
    git_exit_code, git_output = ls_remote(
        repo,
        args.ls_remote_exit_code,
        args.ls_remote_output,
    )
    row = render_row(
        repo=repo,
        api_status=api_status,
        payload=payload,
        git_exit_code=git_exit_code,
        checked_at=args.checked_at,
    )

    if args.write:
        radar_path = plugin_root / "references" / "github-discovery-radar.md"
        original = radar_path.read_text(encoding="utf-8")
        updated = replace_radar(original, repo, row, args.checked_at)
        if updated != original:
            radar_path.write_text(updated, encoding="utf-8")
        changed = "yes" if updated != original else "no"
    else:
        changed = "no"
        print(row)

    print(f"Repo: {repo}")
    print(f"GitHub API status: {api_status}")
    print(f"git ls-remote exit: {git_exit_code}")
    if git_output and not args.ls_remote_output:
        print(f"git ls-remote output: {git_output[:200]}")
    print(f"Radar updated: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
