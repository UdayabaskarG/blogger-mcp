# Authentication

blogger-mcp uses two separate auth layers:

1. **Google OAuth 2.0** — authorizes Blogger API calls (local installed-app flow).
2. **HTTP bearer token** — protects the Streamable HTTP MCP endpoint only ([transports.md](transports.md)).

## Google OAuth (Blogger API)

### Scopes

| Scope | Use |
|-------|-----|
| `https://www.googleapis.com/auth/blogger` | Default — read/write (minimum for management tools) |
| `https://www.googleapis.com/auth/blogger.readonly` | Read-only alternative |

Override with `BLOGGER_MCP_OAUTH_SCOPES` (comma-separated).

### 1. Create a Google Cloud project

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project.

### 2. Enable Blogger API v3

1. **APIs & Services → Library**
2. Search for **Blogger API** → **Enable**

Reference: [Blogger API v3](https://developers.google.com/blogger/docs/3.0/reference).

### 3. OAuth consent screen

1. **APIs & Services → OAuth consent screen**
2. User type: **External** (or **Internal** for Workspace-only)
3. App name, support email, developer contact
4. Add the Blogger scope you need
5. For External apps in **Testing**, add your Google account under **Test users**

### 4. Create a Desktop OAuth client

1. **Credentials → Create credentials → OAuth client ID**
2. Application type: **Desktop app**
3. Download the JSON; store it securely (for example `~/secrets/blogger-credentials.json`)
4. Set `GOOGLE_CLIENT_SECRETS_FILE` to that path

#### Redirect URI

The local provider uses Google’s installed-app **loopback** redirect (`http://localhost:<ephemeral-port>/`). With a Desktop client you normally do **not** register a custom redirect URI.

### 5. Run the local consent flow

```bash
export GOOGLE_CLIENT_SECRETS_FILE=/abs/path/credentials.json
export GOOGLE_TOKEN_FILE=/abs/path/token.json

python -c "from blogger_mcp.auth import authorize; from blogger_mcp.config import load_settings; authorize(load_settings())"
```

This opens a browser, completes consent, and writes a refreshable token to `GOOGLE_TOKEN_FILE` (permissions set to `0600` when the filesystem allows). Later calls use `get_credentials()`, which refreshes the access token when expired.

`LocalOAuthProvider` implements the `AuthProvider` interface so a future remote multi-user OAuth path can plug in without rewriting tools.

### Environment variables

| Variable | Description |
|----------|-------------|
| `GOOGLE_CLIENT_SECRETS_FILE` | Path to Desktop client secrets JSON |
| `GOOGLE_TOKEN_FILE` | Path for the cached user token |
| `BLOGGER_MCP_OAUTH_SCOPES` | Optional comma-separated scopes |
| `BLOGGER_MCP_ACCOUNT_ID` | Optional; namespaces token filename for multi-account local use |

See [`.env.example`](../.env.example).

## HTTP bearer token (MCP endpoint only)

When `--transport http`, set `BLOGGER_MCP_HTTP_AUTH_TOKEN` (or `--http-auth-token`). Clients send:

```http
Authorization: Bearer <token>
```

HTTP mode **refuses to start** without a token unless `--allow-unauthenticated-http` / `BLOGGER_MCP_HTTP_ALLOW_UNAUTHENTICATED=true` (unsafe, off by default).

This does **not** replace Google OAuth; the server still needs valid Blogger credentials to call Google.

## Security practices

- Never commit `.env`, `credentials.json`, `token.json`, or HTTP auth secrets
- Do not log access tokens, refresh tokens, or client secrets
- Rotate Google credentials and HTTP bearer secrets if leaked
- Prefer binding HTTP to `127.0.0.1` unless you intentionally expose it behind TLS/reverse proxy
