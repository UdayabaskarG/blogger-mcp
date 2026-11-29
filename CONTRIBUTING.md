# Contributing

Thanks for helping improve **blogger-mcp**.

## Development setup

1. Python **3.11+** (CI uses 3.11 and 3.12).
2. Clone and install editable with dev extras:

   ```bash
   git clone https://github.com/UdayabaskarG/blogger-mcp.git
   cd blogger-mcp
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

3. Run the suite before opening a PR:

   ```bash
   pytest -q
   ruff check src tests
   ruff format --check src tests
   ```

Optional live checks against a throwaway blog: [docs/integration-testing.md](docs/integration-testing.md) (never required for CI).

## Project conventions

- **API fidelity** — only [Blogger API v3](https://developers.google.com/blogger/docs/3.0/reference) capabilities; document omissions in `docs/tools.md`
- **Safety** — creates are drafts by default; publish/delete require `confirm=true`
- **Secrets** — never commit `.env`, `credentials.json`, `token.json`, or HTTP auth tokens
- **Tests** — mock Google OAuth and the discovery client; no real credentials in CI
- **Logging** — stderr only for application logs (STDIO MCP uses stdout)
- **PRs** — small, focused; describe user-facing behavior and test coverage

## Pull request checklist

- [ ] `pytest -q` and `ruff check` pass
- [ ] Docs updated if CLI flags, env vars, or tools changed
- [ ] No invented Blogger API methods
- [ ] Confirm gates preserved for destructive tools

## Issues

Use GitHub Issues with the provided templates (bug / feature). For security reports, see [SECURITY.md](SECURITY.md).

## Code layout

```
src/blogger_mcp/
  server.py, transport.py, config.py, auth.py, blogger_api.py, exceptions.py
  models/   # Blog, Post, Comment, Page
  tools/    # MCP tool modules + registration helpers
tests/      # mocked unit + FastMCP discovery/execution
docs/       # install, auth, transports, tools, troubleshooting
examples/   # Codex + Claude client configs
```
