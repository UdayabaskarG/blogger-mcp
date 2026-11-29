# Transports

blogger-mcp supports two FastMCP transports.

## STDIO (default)

For local MCP clients (Codex, Claude Code, Claude Desktop):

```bash
blogger-mcp
# or
blogger-mcp --transport stdio
```

- Protocol traffic uses **stdout**.
- Application logs go to **stderr** only (`BLOGGER_MCP_LOG_LEVEL`).
- Startup banner is off by default (`--banner` to enable).

## Streamable HTTP

```bash
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"
blogger-mcp --transport http --host 127.0.0.1 --port 8000
```

Equivalent env: `BLOGGER_MCP_TRANSPORT=http`, `BLOGGER_MCP_HOST`, `BLOGGER_MCP_PORT`, `BLOGGER_MCP_HTTP_PATH` (default `/mcp`).

### Authentication

HTTP mode uses FastMCP `StaticTokenVerifier` with a shared bearer token:

```http
Authorization: Bearer <BLOGGER_MCP_HTTP_AUTH_TOKEN>
```

- Starting HTTP **without** a token raises a configuration error.
- `--allow-unauthenticated-http` / `BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED=true` is **unsafe, off by default**, for local experiments only.

Google OAuth (Blogger API) is separate from this HTTP gate: the bearer token protects the MCP endpoint; Google credentials still authorize Blogger API calls.
