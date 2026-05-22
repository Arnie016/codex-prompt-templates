# GitHub Discovery Radar

Purpose: preserve dated evidence for public discovery, trend, and popularity
claims about the Codex Prompt Templates pack and the broader agent-skill
ecosystem.

Last reviewed: 2026-05-22 UTC. Candidate public repo URL rechecked
2026-05-22T09:21:00Z.

## Sources Checked

| Source | Evidence | Decision |
|---|---|---|
| OpenAI Codex skills docs | `https://developers.openai.com/codex/skills` says skills package instructions, resources, and optional scripts; Codex uses progressive disclosure and relies on `name`, `description`, and file path before loading full instructions. | Verified: keep skills focused and descriptions front-loaded. |
| GitHub repository topics docs | `https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics` says topics help users explore repositories in a subject area and find related repositories. | Verified: GitHub topics are worth setting after public repo creation. |
| GitHub repository search docs | `https://github.com/github/docs/blob/main/content/search-github/searching-on-github/searching-for-repositories.md` documents `in:readme`, `in:topics`, `stars:`, `pushed:`, and `topic:` qualifiers. | Verified: use structured queries for discovery checks. |
| `https://github.com/openai/skills` and GitHub API `repos/openai/skills` | API returned `openai/skills`, 19,722 stars, 1,306 forks, created `2025-11-25T06:25:42Z`, updated `2026-05-21T06:39:57Z`, pushed `2026-05-20T20:51:03Z`; GitHub page showed the repo as a Codex skills catalog. | Verified: official skills catalog is a strong ecosystem anchor, not social proof for this pack. |
| GitHub API `repos/arnie016/codex-prompt-templates` | API returned `Arnie016/codex-prompt-templates`, 0 stars, 0 forks, license `unknown`, created `2026-05-22T09:19:38Z`, updated `2026-05-22T09:19:39Z`, pushed `2026-05-22T09:19:39Z`; `git ls-remote https://github.com/arnie016/codex-prompt-templates.git HEAD` failed with exit code 2 at 2026-05-22T09:21:00Z. | Verified: the candidate public URL is visible through the GitHub API and should be checked with `make public-readiness` before release. |

## Search Checks

GitHub API searches were unauthenticated, sorted by stars, and run on
2026-05-21 UTC. Results are useful for direction, not for "best" or "top"
claims.

| Query | Result | Interpretation |
|---|---|---|
| `codex skills in:readme,description` | `total_count` 158,296; top results included broad repos such as `public-apis/public-apis`, `openclaw/openclaw`, and `vinta/awesome-python`. | Noisy: broad terms over-match popular repos and should not drive positioning alone. |
| `agent-skills codex in:readme,description` | `total_count` 24,478; top results were still mixed and not necessarily Codex skill packs. | Noisy: phrase overlap is not enough evidence. |
| `SKILL.md codex in:readme,description` | `total_count` 34,275; top results included agent tooling and MCP catalogs. | Directional: useful for candidates to inspect, not ranking. |
| `topic:agent-skills codex` | `total_count` 975; top results included `ComposioHQ/awesome-claude-skills`, `nexu-io/open-design`, and `VoltAgent/awesome-agent-skills`. | Verified as a discoverability lane; still inspect each repo before using it as pattern evidence. |

## Current Decisions

- Keep the public title `Codex Prompt Templates & Agent Skills`; it matches the
  exact prompt-template search lane while preserving the official skills
  vocabulary and Codex compatibility.
- Keep README and metadata terms around `Agent Skills`, `Codex skills`,
  `OpenAI Codex`, `MCP`, `SKILL.md`, and `agentic workflow`, but use them as
  accurate descriptors rather than hype.
- Before publishing or announcing, verify the actual GitHub repo URL, topics,
  README first screen, clone command, CI badge, license, and scrubbed export.
- Do not claim "official", "best", "largest", "trending", install counts, or
  token savings without dated evidence.
- Treat external skill-pack, MCP, hook, or installer repos as inspiration-only
  until `$sandbox-source-intake` and `$mcp-safety-review` have passed.

## Refresh Checklist

1. Refresh this pack's exact public repo visibility evidence:

   ```bash
   make -C plugins/codex-supercharge refresh-discovery-radar
   ```

2. Check any other exact repo:

   ```bash
   curl -sS -H 'Accept: application/vnd.github+json' \
     https://api.github.com/repos/Arnie016/codex-prompt-templates
   ```

3. Check topic/search lanes:

   ```bash
   curl -sS -G -H 'Accept: application/vnd.github+json' \
     --data-urlencode 'q=topic:agent-skills codex' \
     --data-urlencode 'sort=stars' \
     --data-urlencode 'order=desc' \
     --data-urlencode 'per_page=10' \
     https://api.github.com/search/repositories
   ```

4. Record date, query, total count, top relevant repos, and whether the result is
   `verified`, `unverified`, `noisy`, or `inspiration-only`.
5. Use `$repo-intelligence-brief` for one safe candidate repo and `$repo-to-wiki`
   only when the repo will be revisited across runs.

## Open Questions

- What final GitHub owner/repo will host the public export?
- Which agent-skill directories accept public GitHub repo submissions and what
  metadata do they require?
- After publication, which topics actually appear on the repository page and in
  topic search?
