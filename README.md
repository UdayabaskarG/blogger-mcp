# blogger-mcp

**WIP — Stage 3.** Blog and post MCP tools are registered on FastMCP. Posts are created as drafts; publish/delete require `confirm=true`.

MCP server so clients (Codex, Claude Desktop, Claude Code, and others) can manage Google Blogger via natural language.

## Status

| Stage | Focus | State |
|-------|--------|--------|
| 1 | Repo + project structure | Done |
| 2 | Config, OAuth, Blogger API client | Done |
| 3 | Blog + post MCP tools | **In progress** |
| 4 | Page, comment, label tools | Planned |
| 5 | STDIO + Streamable HTTP transports | Planned |
| 6 | Tests + MCP validation | Planned |
| 7 | Codex / Claude examples | Planned |
| 8 | Docs polish, SECURITY, CONTRIBUTING, CI | Planned |

## Requirements

- Python **3.11+**
- Google Cloud OAuth Desktop client + Blogger API enabled (see [docs/authentication.md](docs/authentication.md))

## Stage 3 tools

- `blogger_list_blogs`, `blogger_get_blog`
- `blogger_list_posts`, `blogger_get_post`, `blogger_create_post` (draft), `blogger_update_post`
- `blogger_publish_post` / `blogger_delete_post` (require `confirm=true`)

## Quick start (Stage 3)

```bash
# Prefer uv or a 3.11+ interpreter
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

python -c "import blogger_mcp; print(blogger_mcp.__version__)"
pytest
```

Console script entry point: `blogger-mcp` (raises `NotImplementedError` until later stages).

## Planned features

- List / get blogs
- Create, update, publish, and delete posts (drafts by default; publish/delete need confirmation)
- Pages, comments, and labels (API-supported operations only)
- Local OAuth first; STDIO + authenticated Streamable HTTP

## Docs

- [Installation](docs/installation.md)
- [Authentication](docs/authentication.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Codex example](examples/codex.md)
- [Claude example](examples/claude.md)

## License

MIT — see [LICENSE](LICENSE).
