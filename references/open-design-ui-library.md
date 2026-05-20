# OpenDesign UI Library Reference

Purpose: compact routing map for using the local `nexu-io/open-design` clone as a UI design reference without loading the full 349 MB repo.

Last reviewed: 2026-05-20 (Asia/Singapore). Source commit: `60bd58a`, commit date `2026-05-19T23:59:48+08:00`.

## Source

- Local clone: `sources/open-design`
- Upstream: `https://github.com/nexu-io/open-design`
- License: Apache-2.0
- Primary folders:
  - `sources/open-design/design-systems/`
  - `sources/open-design/craft/`
  - `sources/open-design/skills/`
- Supporting local pattern: `sources/mcpjam-inspector/design-system`
  shows a compact shared design-system package with exported tokens,
  primitive components, and a token parity test.

## Intake Notes

- Do not run install scripts by default. `package.json` has a `postinstall` script and requires Node `~24` plus `pnpm >=10.33.2 <11`.
- Treat product systems as aesthetic inspiration, not official brand assets.
- Prefer reading one `DESIGN.md` plus one or two craft files rather than loading the whole repo.
- Local count at review time: 151 design-system folders, 150 `DESIGN.md` files, 132 `SKILL.md` folders, 12 craft markdown files.
- Upstream README numbers vary by section: it mentions 72 product systems, 129 bundled design systems, 149 badge count, 31 built-in app skills, and 131 skill badge count. Prefer local file counts for this clone.
- When editing an existing app, inspect local tokens/theme/components first.
  OpenDesign is a translation source, not permission to replace the app's
  visual language wholesale.

## NPX / CLI Sources

Use local files first. Only use remote package commands when the user explicitly wants a fresh external download.

| Source | Command | Use |
|---|---|---|
| Local OpenDesign clone | `sources/open-design/design-systems/<slug>/DESIGN.md` | Fastest and safest default; already contains the cloned library |
| OpenDesign refresh path | `npm view getdesign dist.tarball` then inspect tarball before `scripts/sync-design-systems.ts` | Refresh imported product systems from the package OpenDesign documents |
| getdesign package CLI | `npx getdesign list` | List available external `DESIGN.md` templates before selecting one |
| getdesign package CLI | `npx getdesign <slug>` | Install one selected `DESIGN.md` into a project root |
| future getdesign surface | `npx @getdesign/cli <url>` | External getdesign.app docs advertise URL extraction; verify availability before relying on it |

Safety rule: `npx` runs downloaded code. For automation, inspect package metadata/tarball first and never run it inside a sensitive repo without approval.

## Ordered SaaS Design Systems

| Use case | Primary system | Why |
|---|---|---|
| Dense work management, issue trackers, dev dashboards | `linear-app` | Dark-mode precision, restrained accent use, strong hierarchy for operational UI |
| Infrastructure, deployment, docs-adjacent products | `vercel` | Monochrome discipline, Geist typography, shadow-as-border component language |
| Payments, finance, premium B2B SaaS | `stripe` | Light canvas, blue-tinted shadows, precise form and data presentation |
| Workspace, notes, knowledge tools | `notion` | Warm minimalism, paper-like surfaces, calm hierarchy |
| Developer platform with database/API surface | `supabase` | Dark code-first palette, emerald identity marker, terminal-adjacent components |
| Product analytics and event data | `posthog` | Useful for data-rich dashboards with personality |
| Support, CRM, customer comms | `intercom` | Conversational product tone and support-workflow patterns |
| Docs and developer education | `mintlify` | Documentation layout, navigation, code/content balance |
| Design/collaboration tools | `figma`, `miro`, `airtable` | Good for canvas, object, and collaborative editing surfaces |
| Automation/integration products | `zapier`, `composio` | Workflow-builder patterns and integration-heavy UI |

## Broader Website Routing

| Website type | Start with | Alternative |
|---|---|---|
| Best default SaaS app | `linear-app` | `vercel` |
| Best default SaaS landing | `stripe` | `vercel` |
| Startup homepage | `vercel` | `stripe` |
| Enterprise platform | `ibm` | `cisco` |
| AI product | `claude` | `openai`, `x-ai`, `mistral-ai` |
| Developer docs | `mintlify` | `vercel` |
| Open-source developer tool | `supabase` | `github`, `opencode-ai` |
| Analytics dashboard | `posthog` | `dashboard`, `linear-app` |
| Creator/community product | `figma` | `miro`, `airtable` |
| Consumer marketplace | `airbnb` | `shopify` |
| Fashion/retail | `nike` | `starbucks` |
| Media/editorial | `wired` | `theverge`, `editorial` |
| Luxury/object page | `ferrari` | `lamborghini`, `bugatti`, `premium` |
| Fintech exchange/trading | `coinbase` | `kraken`, `binance`, `trading-terminal` |
| Minimal utility | `minimal` | `clean`, `simple` |
| Bold experimental page | `brutalism` | `neobrutalism`, `cosmic`, `vibrant` |

## Full Local Design-System Slugs

Use this list to avoid guessing file names. All entries live under `sources/open-design/design-systems/<slug>/`.

`agentic`, `airbnb`, `airtable`, `ant`, `apple`, `application`, `arc`, `artistic`, `atelier-zero`, `bento`, `binance`, `bmw`, `bmw-m`, `bold`, `brutalism`, `bugatti`, `cafe`, `cal`, `canva`, `cisco`, `claude`, `clay`, `claymorphism`, `clean`, `clickhouse`, `cohere`, `coinbase`, `colorful`, `composio`, `contemporary`, `corporate`, `cosmic`, `creative`, `cursor`, `dashboard`, `default`, `discord`, `dithered`, `doodle`, `dramatic`, `duolingo`, `editorial`, `elegant`, `elevenlabs`, `energetic`, `enterprise`, `expo`, `expressive`, `fantasy`, `ferrari`, `figma`, `flat`, `framer`, `friendly`, `futuristic`, `github`, `glassmorphism`, `gradient`, `hashicorp`, `hud`, `huggingface`, `ibm`, `intercom`, `kami`, `kraken`, `lamborghini`, `levels`, `linear-app`, `lingo`, `loom`, `lovable`, `luxury`, `mastercard`, `material`, `meta`, `minimal`, `minimax`, `mintlify`, `miro`, `mission-control`, `mistral-ai`, `modern`, `mongodb`, `mono`, `neobrutalism`, `neon`, `neumorphism`, `nike`, `notion`, `nvidia`, `ollama`, `openai`, `opencode-ai`, `pacman`, `paper`, `perplexity`, `perspective`, `pinterest`, `playstation`, `posthog`, `premium`, `professional`, `publication`, `raycast`, `refined`, `renault`, `replicate`, `resend`, `retro`, `revolut`, `runwayml`, `sanity`, `sentry`, `shadcn`, `shopify`, `simple`, `skeumorphism`, `slack`, `sleek`, `spacex`, `spacious`, `spotify`, `starbucks`, `storytelling`, `stripe`, `supabase`, `superhuman`, `tesla`, `tetris`, `theverge`, `together-ai`, `totality-festival`, `trading-terminal`, `uber`, `urdu`, `vercel`, `vibrant`, `vintage`, `vodafone`, `voltagent`, `warm-editorial`, `warp`, `webex`, `webflow`, `wechat`, `wired`, `wise`, `x-ai`, `xiaohongshu`, `zapier`.

## Useful OpenDesign Skill Families

The repo also contains many `SKILL.md` folders. For website work, these are the first ones to inspect:

| Need | OpenDesign skill |
|---|---|
| General frontend taste pass | `frontend-design`, `taste-skill`, `ui-ux-pro-max` |
| Web design rules | `web-design-guidelines`, `design-md`, `platform-design` |
| Landing or hero page | `poster-hero`, `frontend-skill`, `artifacts-builder` |
| Dashboard/data visuals | `data-report`, `d3-visualization`, `frame-data-chart-nyt` |
| Login/signup flow | `login-flow`, `paywall-upgrade-cro` |
| Design critique | `design-review`, `plan-design-review`, `creative-director` |
| Brand extraction | `brand-guidelines`, `theme-factory`, `color-expert` |
| Motion and scroll | `gsap-core`, `gsap-react`, `gsap-scrolltrigger`, `gsap-timeline` |
| Slides/decks | `deck-guizang-editorial`, `deck-swiss-international`, `frontend-slides` |
| Screenshots/marketing | `screenshots-marketing`, `full-page-screenshot`, `mockup-device-3d` |

## Craft Files To Pair

| Need | Read |
|---|---|
| Any UI | `sources/open-design/craft/typography.md`, `sources/open-design/craft/color.md` |
| Landing/marketing/deck | `sources/open-design/craft/anti-ai-slop.md`, `sources/open-design/craft/typography-hierarchy.md` |
| Dashboards/forms/apps | `sources/open-design/craft/state-coverage.md`, `sources/open-design/craft/accessibility-baseline.md` |
| Motion-heavy flows | `sources/open-design/craft/animation-discipline.md` |
| Forms | `sources/open-design/craft/form-validation.md` |

## Selection Rules

- Choose `linear-app` for serious productivity SaaS when the user did not request a brand direction.
- Choose `vercel` for developer tooling and deployment surfaces.
- Choose `stripe` for fintech, pricing, billing, or trust-heavy conversion pages.
- Choose `notion` for docs, personal productivity, knowledge bases, or warmer B2B tools.
- Choose `supabase` for database, API, open-source, and terminal-native products.
- Avoid mixing more than two systems; conflicting typography and radii usually make the result worse.

## Existing App Token Pattern

Before applying an OpenDesign system to an existing repo, look for:

- token files such as `tokens.css`, `tokens.ts`, theme modules, Tailwind config,
  CSS variables, or component package exports
- primitive component packages and package `exports`
- visual or parity tests that keep generated token files synchronized
- screenshot, Playwright, Storybook, or Vitest coverage for UI states

Evidence pattern: `sources/mcpjam-inspector/design-system/package.json`
exports `tokens.css`, `tokens.ts`, `cn`, and primitive components, while
`sources/mcpjam-inspector/design-system/src/__tests__/tokens-parity.test.ts`
checks that the TypeScript token export exactly matches the CSS source. When a
target app has this shape, preserve it and map OpenDesign choices onto the
existing token boundary.

## Review Checklist

- Typography has a deliberate scale, not one hero size reused everywhere.
- Accent color appears sparingly and has a functional role.
- Cards, borders, shadows, and radii match the selected system.
- Existing tokens/components were inspected before external inspiration was applied.
- Empty/loading/error/success states exist for stateful UI.
- Interactive controls have focus states, labels, and enough touch target size.
- Copy is domain-specific; no filler or invented metrics.
