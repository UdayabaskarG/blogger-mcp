# blogger-mcp

**Blogger MCP Server** — manage [Google Blogger](https://www.blogger.com/) from MCP clients (Codex, Claude Desktop, Claude Code, and others) via natural language.

Built with Python 3.11+, [FastMCP](https://gofastmcp.com/) 4.2.4, and the official [Blogger API v3](https://developers.google.com/blogger/docs/3.0/reference).

## Features

- **20 MCP tools** for blogs, posts, pages, comments, labels, and search
- **Drafts by default** — publish and delete require `confirm=true`
- **Local Google OAuth** (installed-app loopback) with token refresh
- **STDIO** for local clients; **Streamable HTTP** with bearer-token auth for remote use
- **Mocked test suite** — no Google credentials required for CI

## Architecture

```mermaid
flowchart LR
  Client["MCP client<br/>Codex / Claude"] -->|STDIO or HTTP + Bearer| Server["blogger-mcp<br/>FastMCP"]
  Server --> Tools["Tools<br/>blogs · posts · pages · comments · labels"]
  Tools --> API["BloggerClient"]
  API --> Google["Google Blogger API v3"]
  Server --> Auth["LocalOAuthProvider"]
  Auth --> Secrets["credentials.json + token.json<br/>gitignored"]
```

## Requirements

- Python **3.11+**
- Google Cloud project with **Blogger API** enabled
- OAuth 2.0 **Desktop** client JSON

## Install

### From GitHub (editable)

```bash
git clone https://github.com/UdayabaskarG/blogger-mcp.git
cd blogger-mcp
python3.12 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### Verify

```bash
python -c "import blogger_mcp; print(blogger_mcp.__version__)"
blogger-mcp --help
pytest -q && ruff check src tests
```

Full steps: [docs/installation.md](docs/installation.md).

## OAuth setup (summary)

1. Enable **Blogger API** in Google Cloud Console.
2. Create an OAuth **Desktop** client; download JSON as `credentials.json` (keep it outside the repo).
3. Set env vars (see [`.env.example`](.env.example)):

   ```bash
   export GOOGLE_CLIENT_SECRETS_FILE=/abs/path/credentials.json
   export GOOGLE_TOKEN_FILE=/abs/path/token.json
   ```

4. Run the local consent flow once:

   ```bash
   python -c "from blogger_mcp.auth import authorize; from blogger_mcp.config import load_settings; authorize(load_settings())"
   ```

Details: [docs/authentication.md](docs/authentication.md).

## Run

```bash
# Local STDIO (default) — protocol on stdout, logs on stderr
blogger-mcp --transport stdio

# Streamable HTTP — bearer token required
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"
blogger-mcp --transport http --host 127.0.0.1 --port 8000 --http-path /mcp
```

CLI flags: `--transport`, `--host`, `--port`, `--http-path`, `--log-level`, `--http-auth-token`, `--allow-unauthenticated-http` (unsafe, off by default), `--banner`.

See [docs/transports.md](docs/transports.md).

## MCP client setup

| Client | Guide |
|--------|--------|
| OpenAI Codex | [examples/codex.md](examples/codex.md) |
| Claude Desktop / Claude Code | [examples/claude.md](examples/claude.md) |

## MCP tools

| Area | Tools |
|------|--------|
| Blogs | `blogger_list_blogs`, `blogger_get_blog` |
| Posts | `blogger_list_posts`, `blogger_get_post`, `blogger_create_post` (draft), `blogger_update_post`, `blogger_publish_post`†, `blogger_delete_post`† |
| Pages | `blogger_list_pages`, `blogger_get_page`, `blogger_create_page` (draft), `blogger_update_page`, `blogger_delete_page`† |
| Comments | `blogger_list_comments`, `blogger_get_comment`, `blogger_approve_comment`, `blogger_delete_comment`† |
| Labels / search | `blogger_list_labels`‡, `blogger_get_post_url`, `blogger_search_posts` |

† Requires `confirm=true`.  
‡ Aggregated from `Posts.list` — Blogger API v3 has no Labels resource.

Full notes: [docs/tools.md](docs/tools.md).

## Example prompts

- “List my Blogger blogs.”
- “Create a **draft** post on blog `<ID>` titled ‘Hello MCP’ — do not publish.”
- “Publish post `<POST_ID>` on blog `<ID>` with `confirm=true`.”
- “Search posts on blog `<ID>` for ‘MCP’, then list labels.”
- “Delete draft post `<POST_ID>` with `confirm=true`.”

## Configuration reference

| Variable | Purpose |
|----------|---------|
| `GOOGLE_CLIENT_SECRETS_FILE` | OAuth client secrets JSON path |
| `GOOGLE_TOKEN_FILE` | Cached OAuth token path |
| `BLOGGER_MCP_OAUTH_SCOPES` | Comma-separated scopes (default: `blogger`) |
| `BLOGGER_MCP_TRANSPORT` | `stdio` (default) or `http` |
| `BLOGGER_MCP_HOST` / `PORT` / `HTTP_PATH` | HTTP bind (`127.0.0.1:8000`, `/mcp`) |
| `BLOGGER_MCP_HTTP_AUTH_TOKEN` | Bearer token for HTTP mode |
| `BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED` | Unsafe; default `false` |
| `BLOGGER_MCP_LOG_LEVEL` | stderr logging level |
| `BLOGGER_MCP_ACCOUNT_ID` | Optional local token namespacing |

Template: [`.env.example`](.env.example).

## Documentation

- [Installation](docs/installation.md) · [Authentication](docs/authentication.md) · [Transports](docs/transports.md)
- [Tools](docs/tools.md) · [Troubleshooting](docs/troubleshooting.md)
- [Acceptance tests](docs/acceptance-tests.md) · [Integration testing (optional)](docs/integration-testing.md)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## License

[MIT](LICENSE) © UdayabaskarG
