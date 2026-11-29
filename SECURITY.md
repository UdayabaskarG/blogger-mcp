# Security Policy

## Supported versions

Security fixes target the latest published release and `main`. Pre-1.0 versions may receive fixes on a best-effort basis.

## Reporting a vulnerability

**Do not** open a public GitHub issue for security reports.

Prefer:

1. [GitHub private vulnerability reporting](https://github.com/UdayabaskarG/blogger-mcp/security/advisories/new) if enabled for this repository, or
2. Contact the maintainer via the methods listed on [UdayabaskarG](https://github.com/UdayabaskarG)

Include:

- Description and impact
- Reproduction steps
- Affected version / commit
- Any suggested fix

You should receive an acknowledgment when practical. Please give reasonable time for a fix before public disclosure.

## Credential handling

### Never commit

- `.env` (use `.env.example` only)
- `credentials.json` / OAuth client secrets
- `token.json` / refresh tokens
- `BLOGGER_MCP_HTTP_AUTH_TOKEN` values

These paths are listed in `.gitignore`. Prefer storing secrets outside the clone.

### Runtime practices

- Google tokens are written with mode `0600` when the OS allows
- Application logs go to **stderr**; tokens and client secrets must not be logged
- HTTP mode requires a bearer token by default (`StaticTokenVerifier`); `--allow-unauthenticated-http` is unsafe and off by default
- Prefer binding HTTP to `127.0.0.1` unless fronted by TLS and access controls
- Publish/delete MCP tools require explicit `confirm=true`

### Separation of concerns

| Secret | Purpose |
|--------|---------|
| Google OAuth client + token | Access to the user’s Blogger data |
| `BLOGGER_MCP_HTTP_AUTH_TOKEN` | Access to the MCP HTTP endpoint only |

Compromising the HTTP bearer token does not grant Google access by itself, but it does allow callers to invoke tools **as** the process that holds Google credentials — treat both as sensitive.

## Dependency / supply chain

Pin versions in `pyproject.toml`. Review Dependabot/security advisories for FastMCP, Google API clients, and Pydantic when upgrading.
