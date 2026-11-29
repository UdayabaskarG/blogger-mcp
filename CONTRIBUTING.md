# Contributing

Thanks for your interest in **blogger-mcp**. This project is early (Stage 1 scaffold).

## Development setup

1. Use Python 3.11+.
2. Clone the repo and install in editable mode:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

3. Run tests and lint:

   ```bash
   pytest
   ruff check src tests
   ```

## Guidelines

- Prefer small, focused PRs.
- Do not commit secrets (`.env`, `credentials.json`, `token.json`).
- Draft posts by default; publish/delete must require explicit confirmation.
- Only implement Blogger API v3 capabilities that are documented by Google.
- Unit tests should mock Google APIs — no real credentials required.

## Issues

Use GitHub Issues for bugs and feature requests. Templates are under `.github/ISSUE_TEMPLATE/`.
