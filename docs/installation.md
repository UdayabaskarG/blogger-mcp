# Installation

## Requirements

- Python **3.11+** (3.12 recommended; 3.13 supported in packaging metadata)
- `pip` and a virtual environment (`venv` or `uv`)
- Network access to install dependencies from PyPI
- For real Blogger access: Google Cloud OAuth Desktop client (see [authentication.md](authentication.md))

## Install from GitHub

```bash
git clone https://github.com/UdayabaskarG/blogger-mcp.git
cd blogger-mcp
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

With `uv`:

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

This installs the `blogger-mcp` console script and development extras (`pytest`, `ruff`).

## Verify

```bash
python -c "import blogger_mcp; print(blogger_mcp.__version__)"
blogger-mcp --help
pytest -q
ruff check src tests
```

## Configure

1. Copy [`.env.example`](../.env.example) to `.env` (optional; env vars also work without a file).
2. Set `GOOGLE_CLIENT_SECRETS_FILE` and `GOOGLE_TOKEN_FILE` to absolute paths outside the repo when possible.
3. Complete OAuth ([authentication.md](authentication.md)).
4. Run STDIO or HTTP ([transports.md](transports.md)).

## Wire an MCP client

- [Codex](../examples/codex.md)
- [Claude Desktop / Claude Code](../examples/claude.md)

## Uninstall

```bash
pip uninstall blogger-mcp
# or remove the virtualenv
```
