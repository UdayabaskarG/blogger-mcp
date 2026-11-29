# blogger-mcp

**WIP — Stage 6.** Full MCP tool surface, STDIO + authenticated HTTP, and mocked acceptance/MCP discovery–execution coverage. Drafts by default; destructive actions require `confirm=true`.

MCP server so clients (Codex, Claude Desktop, Claude Code, and others) can manage Google Blogger via natural language.

## Status

| Stage | Focus | State |
|-------|--------|--------|
| 1 | Repo + project structure | Done |
| 2 | Config, OAuth, Blogger API client | Done |
| 3 | Blog + post MCP tools | Done |
| 4 | Page, comment, label tools | Done |
| 5 | STDIO + Streamable HTTP transports | Done |
| 6 | Tests + MCP validation | **In progress** |
| 7 | Codex / Claude examples | Planned |
| 8 | Docs polish, SECURITY, CONTRIBUTING, CI | Planned |

## Requirements

- Python **3.11+**
- Google Cloud OAuth Desktop client + Blogger API enabled (see [docs/authentication.md](docs/authentication.md))

## MCP tools

- Blogs: `blogger_list_blogs`, `blogger_get_blog`
- Posts: `blogger_list_posts`, `blogger_get_post`, `blogger_create_post` (draft), `blogger_update_post`, `blogger_publish_post` / `blogger_delete_post` (`confirm=true`)
- Pages: `blogger_list_pages`, `blogger_get_page`, `blogger_create_page` (draft), `blogger_update_page`, `blogger_delete_page` (`confirm=true`)
- Comments: `blogger_list_comments`, `blogger_get_comment`, `blogger_approve_comment`, `blogger_delete_comment` (`confirm=true`)
- Labels / search: `blogger_list_labels` (from Posts.list), `blogger_get_post_url`, `blogger_search_posts`

## Quick start (Stage 6)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Local STDIO (default) — logs on stderr only
blogger-mcp --transport stdio

# Streamable HTTP — requires bearer token
export BLOGGER_MCP_HTTP_AUTH_TOKEN="long-random-secret"
blogger-mcp --transport http --host 127.0.0.1 --port 8000
```

See [docs/transports.md](docs/transports.md) for CLI flags and auth details.

## Planned features

- List / get blogs
- Create, update, publish, and delete posts (drafts by default; publish/delete need confirmation)
- Pages, comments, and labels (API-supported operations only)
- Local OAuth first; STDIO + authenticated Streamable HTTP

## Docs

- [Installation](docs/installation.md)
- [Authentication](docs/authentication.md)
- [Transports](docs/transports.md)
- [Tools](docs/tools.md)
- [Acceptance tests](docs/acceptance-tests.md)
- [Integration testing (optional, live)](docs/integration-testing.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Codex example](examples/codex.md)
- [Claude example](examples/claude.md)

## License

MIT — see [LICENSE](LICENSE).
