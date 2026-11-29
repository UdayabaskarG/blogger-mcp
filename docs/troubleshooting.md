# Troubleshooting

> Stage 1 stub — expand as features land.

## Import errors

Ensure Python ≥ 3.11 and an editable install:

```bash
pip install -e ".[dev]"
python -c "import blogger_mcp"
```

Or set `PYTHONPATH=src`.

## Secrets accidentally committed

Rotate OAuth credentials in Google Cloud Console immediately. Remove secrets from git history if needed.

## NotImplementedError

Stage 1 modules intentionally raise `NotImplementedError`. See the README stage table for when each area is planned.
