# Security Policy

Codex Agent Skills are executable workflow instructions. Treat them like code.

## Supported Scope

Security reports should focus on:

- leaked secrets in examples, configs, logs, or references
- unsafe install instructions
- skills that run untrusted code without review
- MCP/tool surfaces with broad filesystem, credential, account, browser,
  payment, messaging, or cloud access
- scripts that can delete, overwrite, exfiltrate, or execute unexpectedly
- prompt-injection paths in skill or reference content

## Report A Vulnerability

Open a private security advisory if the repository is public and advisories are
enabled. Otherwise, open an issue that describes the risk without including live
secrets or exploit-ready credentials.

Include:

- affected file and line
- impact
- reproduction steps that do not expose real credentials
- suggested mitigation, if known

## Handling Secrets

Never commit real API keys, OAuth tokens, session cookies, private keys, or
account identifiers. Use environment variable placeholders such as `${API_KEY}`
in examples.

Use `$auto-skill-safety-mcp-secret-guard` for MCP config hygiene and
`$mcp-safety-review` before installing or trusting fresh MCP/tool servers.
