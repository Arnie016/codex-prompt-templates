#!/usr/bin/env python3
"""Audit plugin-level discovery surfaces for Codex Supercharge.

This complements per-skill validation by checking the files that route users
into skills: the plugin manifest default prompt, skill index, router skill, and
routing-boundary reference.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


SKILL_REF_RE = re.compile(r"\$([a-z0-9][a-z0-9-]*)\b")
REFERENCE_RE = re.compile(r"references/[A-Za-z0-9._/-]+\.md")
CODEX_SKILL_COUNT_RE = re.compile(r"\b(\d+)\s+Codex skills\b")
GITHUB_CLONE_RE = re.compile(
    r"^\s*git\s+clone\s+(?:[^\s]+\s+)*"
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:\s|$)",
    re.MULTILINE,
)
GITHUB_RADAR_REPO_RE = re.compile(r"`repos/([^`]+)`")


@dataclass(frozen=True)
class Finding:
    priority: str
    surface: str
    message: str


def parse_args() -> argparse.Namespace:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="Audit Codex Supercharge plugin discovery and routing surfaces."
    )
    parser.add_argument(
        "--plugin-root",
        default=str(default_root),
        help="Path to the plugin root (default: parent of this script directory).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit nonzero for P2/P3 findings, not only P1 discovery failures.",
    )
    parser.add_argument(
        "--public-readiness",
        action="store_true",
        help=(
            "Also audit publication-only surfaces such as manifest URLs that "
            "point at GitHub repos still recorded as invisible."
        ),
    )
    return parser.parse_args()


def parse_frontmatter_name(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""

    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            block = lines[1:index]
            break
    else:
        return ""

    for line in block:
        match = re.match(r"^name:\s*['\"]?([^'\"]+)['\"]?\s*$", line)
        if match:
            return match.group(1).strip()
    return ""


def discover_skills(plugin_root: Path) -> tuple[set[str], list[Finding]]:
    findings: list[Finding] = []
    skills_root = plugin_root / "skills"
    if not skills_root.is_dir():
        return set(), [Finding("P1", "skills", f"Missing skills dir: {skills_root}")]

    skills: set[str] = set()
    for skill_dir in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            findings.append(
                Finding(
                    "P1",
                    skill_dir.name,
                    f"Skill directory is missing SKILL.md: {skill_dir / 'SKILL.md'}",
                )
            )

    for skill_md in sorted(skills_root.glob("*/SKILL.md")):
        folder_name = skill_md.parent.name
        frontmatter_name = parse_frontmatter_name(skill_md)
        skills.add(folder_name)
        if not frontmatter_name:
            findings.append(
                Finding("P1", folder_name, f"Missing frontmatter name in {skill_md}")
            )
        elif frontmatter_name != folder_name:
            findings.append(
                Finding(
                    "P1",
                    folder_name,
                    f"Frontmatter name `{frontmatter_name}` differs from folder `{folder_name}`.",
                )
            )
    return skills, findings


def read_text(path: Path, surface: str, findings: list[Finding]) -> str:
    if not path.is_file():
        findings.append(Finding("P1", surface, f"Missing required file: {path}"))
        return ""
    return path.read_text(encoding="utf-8")


def skill_refs(text: str) -> set[str]:
    return set(SKILL_REF_RE.findall(text))


def reference_paths(text: str) -> set[str]:
    return set(REFERENCE_RE.findall(text))


def check_refs(
    *,
    surface: str,
    text: str,
    plugin_root: Path,
    skills: set[str],
    findings: list[Finding],
) -> set[str]:
    refs = skill_refs(text)
    for ref in sorted(refs - skills):
        findings.append(Finding("P1", surface, f"Unknown skill reference `${ref}`."))

    for ref_path in sorted(reference_paths(text)):
        if not (plugin_root / ref_path).is_file():
            findings.append(
                Finding("P1", surface, f"Missing referenced file `{ref_path}`.")
            )
    return refs


def load_manifest(plugin_root: Path, findings: list[Finding]) -> dict:
    manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
    if not manifest_path.is_file():
        findings.append(Finding("P1", "manifest", f"Missing manifest: {manifest_path}"))
        return {}

    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        findings.append(Finding("P1", "manifest", f"Invalid JSON: {exc}"))
        return {}


def check_skill_count_claims(
    *, plugin_root: Path, skills: set[str], findings: list[Finding]
) -> None:
    """Catch stale public-release copy like `28 Codex skills` after skill growth."""
    expected = len(skills)
    candidate_files = [
        plugin_root / "README.md",
        plugin_root / "DISCOVERY.md",
        plugin_root / "EXAMPLES.md",
    ]

    for path in candidate_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for match in CODEX_SKILL_COUNT_RE.finditer(text):
            claimed = int(match.group(1))
            if claimed != expected:
                findings.append(
                    Finding(
                        "P2",
                        path.name,
                        f"Claims `{claimed} Codex skills`, but discovered {expected}.",
                    )
                )


def github_radar_404_repos(plugin_root: Path) -> set[str]:
    """Return owner/repo values currently recorded as invisible in the radar ref."""
    radar_path = plugin_root / "references" / "github-discovery-radar.md"
    if not radar_path.is_file():
        return set()

    invisible: set[str] = set()
    for line in radar_path.read_text(encoding="utf-8").splitlines():
        if "Returned HTTP 404" not in line:
            continue
        match = GITHUB_RADAR_REPO_RE.search(line)
        if match:
            invisible.add(match.group(1).strip().lower())
    return invisible


def check_public_clone_claims(plugin_root: Path, findings: list[Finding]) -> None:
    """Prevent live clone commands for repos the dated radar still marks 404."""
    invisible_repos = github_radar_404_repos(plugin_root)
    if not invisible_repos:
        return

    candidate_files = [
        plugin_root / "README.md",
        plugin_root / "DISCOVERY.md",
        plugin_root / "EXAMPLES.md",
    ]
    for path in candidate_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for match in GITHUB_CLONE_RE.finditer(text):
            repo_id = f"{match.group(1)}/{match.group(2)}".lower()
            if repo_id in invisible_repos:
                findings.append(
                    Finding(
                        "P2",
                        path.name,
                        "Clone command points to "
                        f"`https://github.com/{repo_id}.git`, but "
                        "`references/github-discovery-radar.md` records that "
                        "repo as HTTP 404. Refresh the radar or remove the live "
                        "clone instruction.",
                    )
                )


def github_repo_from_url(value: object) -> str:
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


def check_public_metadata_claims(
    *, plugin_root: Path, manifest: dict, findings: list[Finding]
) -> None:
    """Catch release metadata that points to a repo the radar still marks 404."""
    invisible_repos = github_radar_404_repos(plugin_root)
    if not invisible_repos:
        return

    manifest_fields = [
        ("manifest.homepage", manifest.get("homepage")),
        ("manifest.repository", manifest.get("repository")),
        ("manifest.author.url", manifest.get("author", {}).get("url")),
        (
            "manifest.interface.websiteURL",
            manifest.get("interface", {}).get("websiteURL"),
        ),
        (
            "manifest.interface.privacyPolicyURL",
            manifest.get("interface", {}).get("privacyPolicyURL"),
        ),
        (
            "manifest.interface.termsOfServiceURL",
            manifest.get("interface", {}).get("termsOfServiceURL"),
        ),
    ]

    for surface, value in manifest_fields:
        repo_id = github_repo_from_url(value)
        if repo_id in invisible_repos:
            findings.append(
                Finding(
                    "P2",
                    surface,
                    f"URL points to `https://github.com/{repo_id}`, but "
                    "`references/github-discovery-radar.md` records that repo "
                    "as HTTP 404. Refresh the radar after publication or "
                    "replace the release metadata URL before claiming the "
                    "export is public-ready.",
                )
            )


def audit(plugin_root: Path, public_readiness: bool = False) -> tuple[set[str], list[Finding]]:
    findings: list[Finding] = []
    skills, skill_findings = discover_skills(plugin_root)
    findings.extend(skill_findings)

    index_text = read_text(plugin_root / "SKILL_INDEX.md", "SKILL_INDEX.md", findings)
    index_refs = check_refs(
        surface="SKILL_INDEX.md",
        text=index_text,
        plugin_root=plugin_root,
        skills=skills,
        findings=findings,
    )
    missing_from_index = skills - index_refs
    extra_in_index = index_refs - skills
    for name in sorted(missing_from_index):
        findings.append(Finding("P1", "SKILL_INDEX.md", f"Missing `${name}` entry."))
    for name in sorted(extra_in_index):
        findings.append(Finding("P1", "SKILL_INDEX.md", f"Stale `${name}` entry."))
    if "Installed skills:" not in index_text:
        findings.append(
            Finding("P3", "SKILL_INDEX.md", "Missing `Installed skills:` marker.")
        )

    router_text = read_text(
        plugin_root / "skills" / "codex-supercharge-router" / "SKILL.md",
        "router",
        findings,
    )
    router_refs = check_refs(
        surface="router",
        text=router_text,
        plugin_root=plugin_root,
        skills=skills,
        findings=findings,
    )
    if not router_refs:
        findings.append(Finding("P2", "router", "Router does not reference any skills."))
    if "references/skill-routing-boundaries.md" not in router_text:
        findings.append(
            Finding(
                "P2",
                "router",
                "Router does not point to `references/skill-routing-boundaries.md`.",
            )
        )

    boundaries_text = read_text(
        plugin_root / "references" / "skill-routing-boundaries.md",
        "skill-routing-boundaries.md",
        findings,
    )
    check_refs(
        surface="skill-routing-boundaries.md",
        text=boundaries_text,
        plugin_root=plugin_root,
        skills=skills,
        findings=findings,
    )

    manifest = load_manifest(plugin_root, findings)
    default_prompt = manifest.get("interface", {}).get("defaultPrompt")
    if not isinstance(default_prompt, list) or not default_prompt:
        findings.append(
            Finding("P1", "manifest.defaultPrompt", "Missing non-empty defaultPrompt list.")
        )
        default_prompt_text = ""
    else:
        if not all(isinstance(line, str) and line.strip() for line in default_prompt):
            findings.append(
                Finding(
                    "P1",
                    "manifest.defaultPrompt",
                    "defaultPrompt must contain only non-empty strings.",
                )
            )
        default_prompt_text = "\n".join(default_prompt)

    default_refs = check_refs(
        surface="manifest.defaultPrompt",
        text=default_prompt_text,
        plugin_root=plugin_root,
        skills=skills,
        findings=findings,
    )
    ordered_default_refs = SKILL_REF_RE.findall(default_prompt_text)
    if not ordered_default_refs:
        findings.append(
            Finding("P2", "manifest.defaultPrompt", "No skill references in defaultPrompt.")
        )
    elif ordered_default_refs[0] != "codex-supercharge-router":
        findings.append(
            Finding(
                "P2",
                "manifest.defaultPrompt",
                "First defaultPrompt skill should be `$codex-supercharge-router`.",
            )
        )
    if "mcp-server-lab" in default_refs and "mcp-safety-review" not in default_refs:
        findings.append(
            Finding(
                "P2",
                "manifest.defaultPrompt",
                "Mentions `$mcp-server-lab` without `$mcp-safety-review`.",
            )
        )

    check_skill_count_claims(plugin_root=plugin_root, skills=skills, findings=findings)
    check_public_clone_claims(plugin_root=plugin_root, findings=findings)
    if public_readiness:
        check_public_metadata_claims(
            plugin_root=plugin_root,
            manifest=manifest,
            findings=findings,
        )

    return skills, findings


def print_report(plugin_root: Path, skills: set[str], findings: list[Finding]) -> None:
    counts = {"P1": 0, "P2": 0, "P3": 0}
    for finding in findings:
        counts[finding.priority] = counts.get(finding.priority, 0) + 1

    print("# Plugin Discovery Audit")
    print(f"Plugin root: {plugin_root}")
    print(f"Skills: {len(skills)}")
    print(f"Findings: P1={counts['P1']} P2={counts['P2']} P3={counts['P3']}")
    if findings:
        print()
        for finding in findings:
            print(f"- [{finding.priority}] {finding.surface}: {finding.message}")
    else:
        print("OK")


def main() -> int:
    args = parse_args()
    plugin_root = Path(args.plugin_root).resolve()
    skills, findings = audit(plugin_root, public_readiness=args.public_readiness)
    print_report(plugin_root, skills, findings)

    if any(f.priority == "P1" for f in findings):
        return 1
    if args.strict and findings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
