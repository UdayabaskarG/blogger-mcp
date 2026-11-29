# Optional live integration testing

CI and the default pytest suite **must not** use real Google credentials. They mock OAuth and the Blogger API.

This document describes an **optional, manual** integration check against a dedicated throwaway Blogger blog. Do not run these steps in CI.

## Prerequisites

1. A Google Cloud project with **Blogger API v3** enabled.
2. A Desktop OAuth client JSON (`credentials.json`) used only for testing.
3. A **dedicated test blog** you are willing to create draft posts/pages on (not a production blog).
4. Local env (never committed):

   ```bash
   export GOOGLE_CLIENT_SECRETS_FILE=/path/to/test-credentials.json
   export GOOGLE_TOKEN_FILE=/path/to/test-token.json
   ```

5. Complete local OAuth once (see [authentication.md](authentication.md)).

## Suggested manual smoke script

With the package installed editable and authenticated:

```bash
# Start STDIO server from an MCP client, or exercise tools via a small Python driver:
python - <<'PY'
from blogger_mcp.blogger_api import BloggerClient

client = BloggerClient.from_default_auth()
blogs = client.list_blogs()
print([b.id for b in blogs])
# Pick the test blog id, then create a DRAFT only:
# post = client.insert_post(blog_id, {"title": "mcp-integration", "content": "<p>test</p>"}, is_draft=True)
# Always delete the draft when finished (explicit confirm in MCP tools).
PY
```

## Safety rules

- Prefer **drafts**; never publish to a public blog during integration checks unless intentional.
- Delete test posts/pages/comments when finished.
- Rotate OAuth secrets if a test token leaks.
- Keep `BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED=false` if you also smoke-test HTTP locally; use a throwaway `BLOGGER_MCP_HTTP_AUTH_TOKEN`.

## What CI covers instead

See `tests/test_mcp_discovery_execution.py` and the rest of `tests/` for the mocked acceptance matrix (OAuth, CRUD drafts, confirm gates, rate limit/network errors, MCP discovery/execution, HTTP auth rejection).
