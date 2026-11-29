# OpenAI Codex + blogger-mcp

These snippets match **blogger-mcp** as shipped in this repo (FastMCP **4.2.4**, CLI entry point `blogger-mcp`). Flags are exactly those from `blogger-mcp --help` / [docs/transports.md](../docs/transports.md).

Prerequisites: install the package (`pip install -e .`), complete Google OAuth once ([docs/authentication.md](../docs/authentication.md)), and use absolute paths for credential files.

Codex stores MCP config in `~/.codex/config.toml` under `[mcp_servers.<name>]` (see [Codex MCP docs](https://github.com/openai/codex/blob/main/docs/config.md)).

## Local STDIO

### `~/.codex/config.toml`

```toml
[mcp_servers.blogger]
command = "blogger-mcp"
args = ["--transport", "stdio"]
# Optional: working directory if you prefer relative credential paths
# cwd = "/Users/YOU/path/to/blogger-mcp"
startup_timeout_sec = 20

[mcp_servers.blogger.env]
GOOGLE_CLIENT_SECRETS_FILE = "/ABS/PATH/credentials.json"
GOOGLE_TOKEN_FILE = "/ABS/PATH/token.json"
BLOGGER_MCP_LOG_LEVEL = "INFO"
```

Equivalent without `args` (STDIO is the default transport):

```toml
[mcp_servers.blogger]
command = "blogger-mcp"

[mcp_servers.blogger.env]
GOOGLE_CLIENT_SECRETS_FILE = "/ABS/PATH/credentials.json"
GOOGLE_TOKEN_FILE = "/ABS/PATH/token.json"
```

### CLI

```bash
codex mcp add blogger \
  --env GOOGLE_CLIENT_SECRETS_FILE=/ABS/PATH/credentials.json \
  --env GOOGLE_TOKEN_FILE=/ABS/PATH/token.json \
  -- blogger-mcp --transport stdio
```

Verify:

```bash
codex mcp list
codex mcp get blogger
```

## Remote Streamable HTTP

Start the server yourself (separate terminal). Flags match Stage 5:

```bash
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"
export GOOGLE_CLIENT_SECRETS_FILE="/ABS/PATH/credentials.json"
export GOOGLE_TOKEN_FILE="/ABS/PATH/token.json"

blogger-mcp --transport http --host 127.0.0.1 --port 8000 --http-path /mcp
```

Default path is `/mcp` (`BLOGGER_MCP_HTTP_PATH`). Endpoint: `http://127.0.0.1:8000/mcp`.

### `~/.codex/config.toml`

`bearer_token_env_var` is the **name** of an environment variable that holds the token (not the token string itself):

```toml
[mcp_servers.blogger_http]
url = "http://127.0.0.1:8000/mcp"
bearer_token_env_var = "BLOGGER_MCP_HTTP_AUTH_TOKEN"
startup_timeout_sec = 20
```

Ensure the shell / Codex process has `BLOGGER_MCP_HTTP_AUTH_TOKEN` set to the same secret passed to `blogger-mcp`.

### CLI

```bash
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"

codex mcp add blogger_http \
  --url http://127.0.0.1:8000/mcp \
  --bearer-token-env-var BLOGGER_MCP_HTTP_AUTH_TOKEN
```

Do **not** use `--allow-unauthenticated-http` for anything beyond local experiments.

## Example prompts

Use after the server shows up in Codex’s MCP tool list:

1. **List blogs** — “Using the blogger MCP tools, list my Blogger blogs.”
2. **Inspect a blog** — “Get details for blog id `<BLOG_ID>`.”
3. **Draft post** — “Create a **draft** post on blog `<BLOG_ID>` titled ‘MCP draft’ with a short HTML body. Do not publish.”
4. **Update draft** — “Update post `<POST_ID>` on blog `<BLOG_ID>`: change the title to ‘MCP draft v2’.”
5. **Publish with confirm** — “Publish post `<POST_ID>` on blog `<BLOG_ID>` only if you can set `confirm=true` on `blogger_publish_post`.”
6. **Search** — “Search posts on blog `<BLOG_ID>` for ‘MCP draft’.”
7. **Labels / URL** — “List labels on blog `<BLOG_ID>`, then get the public URL for post `<POST_ID>`.”
8. **Delete with confirm** — “Delete draft post `<POST_ID>` on blog `<BLOG_ID>` with `confirm=true` on `blogger_delete_post`.”

Safety: prefer drafts; never publish/delete without an explicit confirm in the tool call.

## Notes / uncertainties

- Codex MCP keys and CLI flags evolve; if `codex mcp add` rejects an option, prefer editing `~/.codex/config.toml` using the keys above and re-check [Codex config.md](https://github.com/openai/codex/blob/main/docs/config.md).
- Some Codex builds document Streamable HTTP as using an experimental Rust MCP client; expect occasional rough edges on localhost HTTP.
- Ensure `blogger-mcp` is on `PATH` for the Codex process (venv activated, or use an absolute path as `command`).
