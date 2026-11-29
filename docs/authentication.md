# Authentication

> Stage 1 stub — OAuth implementation lands in Stage 2.

## Planned flow

1. Create a Google Cloud project and enable **Blogger API v3**.
2. Create an OAuth 2.0 Desktop client and download `credentials.json`.
3. Place `credentials.json` outside the repo (or keep it local and gitignored).
4. Run the local OAuth flow once; tokens are stored in `token.json` (gitignored).
5. Tokens refresh automatically on subsequent runs.

## Environment

See [`.env.example`](../.env.example) for variable names. Never commit real secrets.
