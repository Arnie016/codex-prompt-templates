# Skill Patterns

Use these patterns to create useful skills without bloating context.

## Good Skill Shape

- One job.
- Clear trigger description.
- Short body with a decision table.
- Detailed examples moved to references.
- Scripts for repeatable mechanics.
- Explicit skip conditions.

## Skill Categories Worth Building

| Category | Good scope |
|---|---|
| Context | Build a compact task brief for a repo or issue |
| Memory | Recall project decisions from markdown or semantic search |
| MCP | Inspect, test, or safely configure one server |
| Safety | Review permissions, install scripts, or write surfaces |
| Domain | Apply a domain checklist such as SEO, finance, research, or AIOps |
| Quality | Validate generated skills, prompts, or tool schemas |

## Do Not Create

- A skill that only repeats common software advice.
- A generic "be better at coding" skill.
- Multiple skills with nearly identical trigger phrases.
- Skills that require the agent to always read a long reference.
- Skills that silently install or run untrusted tools.

## Metadata Rule

The `description` is the routing surface. Include:

- what the skill does
- when to use it
- 3-6 trigger phrases
- required external tools, if any
- skip conditions when relevant

