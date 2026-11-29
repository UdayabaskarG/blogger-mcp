# Installation

> Stage 1 stub — full install guide lands with later stages.

## Requirements

- Python 3.11 or newer
- `pip` or `uv`

## Install from source

```bash
git clone https://github.com/UdayabaskarG/blogger-mcp.git
cd blogger-mcp
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Verify

```bash
python -c "import blogger_mcp; print(blogger_mcp.__version__)"
```

Runtime MCP server and Google OAuth setup are not available until later stages.
