# blogger-mcp

**WIP — Stage 2.** Config, local OAuth, and Blogger API v3 client are implemented. MCP tools are still stubs (Stage 3+).

MCP server so clients (Codex, Claude Desktop, Claude Code, and others) can manage Google Blogger via natural language.

## Status

| Stage | Focus | State |
|-------|--------|--------|
| 1 | Repo + project structure | Done |
| 2 | Config, OAuth, Blogger API client | **In progress** |
| 3 | Blog + post MCP tools | Planned |
| 4 | Page, comment, label tools | Planned |
| 5 | STDIO + Streamable HTTP transports | Planned |
| 6 | Tests + MCP validation | Planned |
| 7 | Codex / Claude examples | Planned |
| 8 | Docs polish, SECURITY, CONTRIBUTING, CI | Planned |

## Requirements

- Python **3.11+**
- Google Cloud OAuth Desktop client + Blogger API enabled (see [docs/authentication.md](docs/authentication.md))

## Quick start (Stage 2)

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
