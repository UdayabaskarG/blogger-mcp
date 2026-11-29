# Claude Desktop / Claude Code integration (stub)

> Stage 1 / Stage 7 placeholder. Full Claude MCP config examples land later.

## Planned Claude Desktop config

Once STDIO transport works (Stage 5+), add something like:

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

Place the snippet in Claude Desktop's MCP settings file. Paths and keys will be confirmed in Stage 7.
