# Troubleshooting

## Import / console script not found

```bash
python -c "import sys; print(sys.version)"   # need 3.11+
pip install -e ".[dev]"
which blogger-mcp
python -c "import blogger_mcp; print(blogger_mcp.__version__)"
```

If imports fail without install, set `PYTHONPATH=src` only for local experiments; prefer the editable install.

## OAuth: client secrets not found

```
ConfigurationError: OAuth client secrets file not found
```

- Check `GOOGLE_CLIENT_SECRETS_FILE` points to an existing Desktop client JSON
- Use an absolute path
- Confirm the file is the **Desktop** client download, not an API key

## OAuth: refresh / authorize failures

```
AuthenticationError: Failed to refresh OAuth access token
AuthenticationError: OAuth authorization failed
```

- Re-run `authorize(load_settings())`
- Ensure the Google account is a consent-screen **test user** if the app is in Testing
- Confirm Blogger API is enabled on the same Cloud project as the OAuth client
- Delete a corrupt `token.json` and re-authorize (never commit that file)

## HTTP transport will not start

```
ConfigurationError: HTTP transport requires authentication
```

Set `BLOGGER_MCP_HTTP_AUTH_TOKEN` or `--http-auth-token`. The unsafe escape hatch `--allow-unauthenticated-http` defaults **off** and should not be used on public hosts.

## HTTP 401 from MCP clients

- Client must send `Authorization: Bearer <same-secret>`
- Codex: `bearer_token_env_var` is the **env var name**, not the raw token
- Claude Code: `--header "Authorization: Bearer …"` or JSON `headers`
- Restart the HTTP server after rotating the token

## Confirm / publish / delete refused

```
ConfirmationRequiredError: … set confirm=true …
```

Destructive tools require an explicit `confirm=true` argument. Creates stay drafts until you call `blogger_publish_post` with confirm.

## API errors (404 / rate limit / network)

Mapped exceptions (no secrets in messages):

| Symptom | Exception |
|---------|-----------|
| Missing resource | `NotFoundError` |
| Quota / rate limit | `RateLimitError` |
| Timeouts / connectivity | `NetworkError` |
| Other Google API errors | `BloggerAPIError` |

Retry with backoff on rate limits; verify blog/post IDs.

## STDIO client shows no tools / hangs

- Ensure `blogger-mcp` is on `PATH` for the client process (or use an absolute `command`)
- Logs go to **stderr**; do not redirect stderr onto stdout
- Avoid `--banner` with STDIO clients
- Check client config JSON/TOML syntax and credential env vars

## Claude Desktop / Codex specific

See [examples/claude.md](../examples/claude.md) and [examples/codex.md](../examples/codex.md). Client UIs change; prefer their current MCP docs if a flag differs.

## Secrets committed by mistake

1. Rotate the Google OAuth client secret in Cloud Console
2. Revoke/refresh user tokens; delete leaked `token.json`
3. Rotate `BLOGGER_MCP_HTTP_AUTH_TOKEN` if exposed
4. Remove secrets from git history if they were pushed
5. See [SECURITY.md](../SECURITY.md)

## Tests failing locally

```bash
pip install -e ".[dev]"
pytest -q
ruff check src tests
```

CI runs the same commands on Python 3.11 and 3.12 — no real Google credentials.
