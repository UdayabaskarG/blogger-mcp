# Codex integration (stub)

> Stage 1 / Stage 7 placeholder. Full Codex MCP config examples land later.

## Planned setup

Add `blogger-mcp` as an MCP server in Codex once the STDIO transport is implemented (Stage 5+):

```json
{
  "mcpServers": {
    "blogger": {
      "command": "blogger-mcp",
      "args": [],
      "env": {
        "GOOGLE_CLIENT_SECRETS_FILE": "/path/to/credentials.json",
        "GOOGLE_TOKEN_FILE": "/path/to/token.json"
      }
    }
  }
}
```

Exact schema may differ by Codex version — verify against current Codex docs when wiring Stage 7.
