# Authentication

blogger-mcp uses **Google OAuth 2.0** with a local installed-app (loopback) flow for the first release. Tokens are stored in a local file you configure; they are never committed to the repository.

Minimum scope (default): `https://www.googleapis.com/auth/blogger`  
Read-only alternative: `https://www.googleapis.com/auth/blogger.readonly`

## 1. Create a Google Cloud project

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or select an existing one).

## 2. Enable Blogger API v3

1. Go to **APIs & Services → Library**.
2. Search for **Blogger API**.
3. Open **Blogger API** and click **Enable**.

Official reference: [Blogger API v3](https://developers.google.com/blogger/docs/3.0/reference).

## 3. Configure the OAuth consent screen

1. Go to **APIs & Services → OAuth consent screen**.
2. Choose **External** (or Internal for Workspace-only apps).
3. Fill in the app name, user support email, and developer contact.
4. Add the Blogger scope you need (`blogger` or `blogger.readonly`).
5. For External apps in testing, add your Google account under **Test users**.

## 4. Create an OAuth client (Desktop)

1. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**.
2. Application type: **Desktop app**.
3. Download the client JSON.
4. Save it somewhere safe (for example `~/secrets/blogger-credentials.json`).
5. Point `GOOGLE_CLIENT_SECRETS_FILE` at that path (see [`.env.example`](../.env.example)).

### Redirect URI

The local flow uses Google's installed-app **loopback** redirect (`http://localhost:<port>/`). Google's Desktop client type handles this; you normally do **not** need to register a custom redirect URI for the Stage 2 local provider.

## 5. Authenticate locally

```bash
# From a Python shell or future CLI helper (Stage 2 API):
from blogger_mcp.auth import authorize
from blogger_mcp.config import load_settings

authorize(load_settings())
```

This opens a browser, completes consent, and writes a refreshable token to `GOOGLE_TOKEN_FILE` (default `token.json`, mode `0600` when the filesystem allows). Subsequent calls use `get_credentials()`, which refreshes the access token when expired.

## Security notes

- Never commit `.env`, `credentials.json`, or `token.json`.
- Do not log access tokens, refresh tokens, or client secrets.
- Rotate credentials in Cloud Console if a secret leaks.
- Multi-user remote OAuth is **not** implemented yet; `AuthProvider` is the extension point for that later.

## Environment variables

See [`.env.example`](../.env.example) for names and placeholders.
