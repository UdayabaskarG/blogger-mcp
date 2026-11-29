# Claude Desktop / Claude Code + blogger-mcp

Snippets match **blogger-mcp** in this repo (FastMCP **4.2.4**, CLI `blogger-mcp`). Only flags from `blogger-mcp --help` / [docs/transports.md](../docs/transports.md) are used.

Prerequisites: `pip install -e .`, Google OAuth complete ([docs/authentication.md](../docs/authentication.md)), absolute credential paths.

## Claude Desktop (local STDIO)

Config file (open via Claude menu → **Settings…** → **Developer** → **Edit Config**):

| OS | Path |
|----|------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |

### `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "blogger": {
      "command": "blogger-mcp",
      "args": ["--transport", "stdio"],
      "env": {
        "GOOGLE_CLIENT_SECRETS_FILE": "/ABS/PATH/credentials.json",
        "GOOGLE_TOKEN_FILE": "/ABS/PATH/token.json",
        "BLOGGER_MCP_LOG_LEVEL": "INFO"
      }
    }
  }
}
```

STDIO is the default, so `"args": ["--transport", "stdio"]` is optional:

```json
{
  "mcpServers": {
    "blogger": {
      "command": "blogger-mcp",
      "env": {
        "GOOGLE_CLIENT_SECRETS_FILE": "/ABS/PATH/credentials.json",
        "GOOGLE_TOKEN_FILE": "/ABS/PATH/token.json"
      }
    }
  }
}
```

Fully quit and restart Claude Desktop. Confirm tools appear in the MCP / tools UI (hammer / connectors panel, depending on app version).

**Remote HTTP on Desktop:** Claude Desktop’s JSON file is for **local stdio** servers. Prefer Claude Code or app **Connectors** for remote URLs; do not invent Desktop-only HTTP keys here.

Logs (if the server fails to start): macOS `~/Library/Logs/Claude/`; Windows `%APPDATA%\Claude\logs`.

## Claude Code (local STDIO)

From [Claude Code MCP docs](https://code.claude.com/docs/en/mcp): for stdio, put the launch command after `--`.

```bash
claude mcp add --transport stdio blogger \
  --env GOOGLE_CLIENT_SECRETS_FILE=/ABS/PATH/credentials.json \
  --env GOOGLE_TOKEN_FILE=/ABS/PATH/token.json \
  --env BLOGGER_MCP_LOG_LEVEL=INFO \
  -- blogger-mcp --transport stdio
```

Or via project `.mcp.json` / `claude mcp add-json` (stdio entry has `command` / `args` / `env`, no `url`):

```bash
claude mcp add-json blogger '{
  "command": "blogger-mcp",
  "args": ["--transport", "stdio"],
  "env": {
    "GOOGLE_CLIENT_SECRETS_FILE": "/ABS/PATH/credentials.json",
    "GOOGLE_TOKEN_FILE": "/ABS/PATH/token.json"
  }
}'
```

Verify:

```bash
claude mcp list
claude mcp get blogger
```

Inside a session, `/mcp` shows connection status and tools.

## Claude Code (Streamable HTTP)

Start blogger-mcp separately:

```bash
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"
export GOOGLE_CLIENT_SECRETS_FILE="/ABS/PATH/credentials.json"
export GOOGLE_TOKEN_FILE="/ABS/PATH/token.json"

blogger-mcp --transport http --host 127.0.0.1 --port 8000 --http-path /mcp
```

Add the remote server (HTTP transport + bearer header). Claude Code treats `--transport http` as Streamable HTTP; JSON may use `"type": "http"` or `"type": "streamable-http"`:

```bash
claude mcp add --transport http blogger-http http://127.0.0.1:8000/mcp \
  --header "Authorization: Bearer ${BLOGGER_MCP_HTTP_AUTH_TOKEN}"
```

Example `.mcp.json` entry:

```json
{
  "mcpServers": {
    "blogger-http": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp",
      "headers": {
        "Authorization": "Bearer ${BLOGGER_MCP_HTTP_AUTH_TOKEN}"
      }
    }
  }
}
```

A `url` entry **without** `"type"` is invalid in Claude Code (treated as broken stdio). Always set `"type": "http"` (or `streamable-http`).

Do not use `--allow-unauthenticated-http` except for throwaway local experiments.

## Example prompts

1. **List blogs** — “Using blogger MCP tools, list my Blogger blogs.”
2. **Get blog** — “Fetch blog `<BLOG_ID>` and summarize name and URL.”
3. **Create draft** — “On blog `<BLOG_ID>`, create a **draft** titled ‘Claude MCP draft’ with a short HTML body. Do not publish.”
4. **Update** — “Update post `<POST_ID>` on `<BLOG_ID>`: set title to ‘Claude MCP draft v2’.”
5. **Publish (confirm)** — “Publish `<POST_ID>` on `<BLOG_ID>` using `blogger_publish_post` with `confirm=true`.”
6. **Pages** — “List pages on blog `<BLOG_ID>`, then create a draft page titled ‘About MCP’.”
7. **Search / labels** — “Search posts on `<BLOG_ID>` for ‘Claude MCP’, then list labels.”
8. **Delete (confirm)** — “Delete post `<POST_ID>` on `<BLOG_ID>` with `blogger_delete_post` and `confirm=true`.”

Prefer drafts; require confirm for publish/delete.

## Notes / uncertainties

- Claude Desktop remote MCP UX moves between **Connectors** and Developer settings; local stdio via `claude_desktop_config.json` remains the documented path for process-based servers.
- Claude Code CLI flags (`--transport`, `--header`, `--env`) follow current docs at [code.claude.com/docs/en/mcp](https://code.claude.com/docs/en/mcp); if your CLI is older, prefer `claude mcp add-json`.
- `blogger-mcp` must be on `PATH` for Desktop/Code, or set `command` to an absolute path (for example your venv’s `.../bin/blogger-mcp`).
