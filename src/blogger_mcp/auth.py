"""Google OAuth 2.0 helpers for Blogger API access.

Local installed-app (loopback) flow is the first-class provider. An
``AuthProvider`` protocol keeps the door open for remote multi-user OAuth
without rewriting callers.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from blogger_mcp.config import BLOGGER_SCOPE, Settings, load_settings
from blogger_mcp.exceptions import AuthenticationError, ConfigurationError

if TYPE_CHECKING:
    from google.auth.credentials import Credentials as GoogleCredentials

logger = logging.getLogger(__name__)

DEFAULT_SCOPES = (BLOGGER_SCOPE,)


class AuthProvider(ABC):
    """Abstract credential provider (local today; remote multi-user later)."""

    @abstractmethod
    def get_credentials(self) -> GoogleCredentials:
        """Return valid credentials, refreshing or authorizing as needed."""

    @abstractmethod
    def authorize(self) -> GoogleCredentials:
        """Run an interactive (or delegated) authorization flow."""


class LocalOAuthProvider(AuthProvider):
    """Installed-app OAuth with a local token file and automatic refresh."""

    def __init__(
        self,
        *,
        client_secrets_file: Path | str,
        token_file: Path | str,
        scopes: list[str] | tuple[str, ...] | None = None,
    ) -> None:
        self.client_secrets_file = Path(client_secrets_file)
        self.token_file = Path(token_file)
        self.scopes = list(scopes) if scopes else list(DEFAULT_SCOPES)

    @classmethod
    def from_settings(cls, settings: Settings) -> LocalOAuthProvider:
        return cls(
            client_secrets_file=settings.client_secrets_file,
            token_file=settings.resolved_token_file(),
            scopes=settings.oauth_scopes,
        )

    def get_credentials(self) -> Credentials:
        """Load token from disk, refresh if expired, or run authorize()."""
        creds = self._load_token()
        if creds and creds.valid:
            return creds

        if creds and creds.expired and creds.refresh_token:
            try:
                logger.info("Refreshing OAuth access token")
                creds.refresh(Request())
            except Exception as exc:  # noqa: BLE001
                # Never include token material in the error message.
                logger.error("OAuth token refresh failed: %s", type(exc).__name__)
                raise AuthenticationError(
                    "Failed to refresh OAuth access token. Re-authorize with authorize()."
                ) from exc
            self._save_token(creds)
            return creds

        logger.info("No valid local token; starting interactive OAuth flow")
        return self.authorize()

    def authorize(self) -> Credentials:
        """Run the local loopback installed-app OAuth flow and persist the token."""
        if not self.client_secrets_file.is_file():
            raise ConfigurationError(
                f"OAuth client secrets file not found: {self.client_secrets_file}. "
                "Download it from Google Cloud Console and set GOOGLE_CLIENT_SECRETS_FILE."
            )

        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(self.client_secrets_file),
                self.scopes,
            )
            # local_server uses loopback redirect (http://localhost) — preferred
            # for desktop / local MCP clients.
            creds = flow.run_local_server(port=0)
        except ConfigurationError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.error("OAuth authorization failed: %s", type(exc).__name__)
            raise AuthenticationError(
                "OAuth authorization failed. Check client secrets and try again."
            ) from exc

        self._save_token(creds)
        logger.info("OAuth authorization succeeded; token stored at configured path")
        return creds

    def _load_token(self) -> Credentials | None:
        if not self.token_file.is_file():
            return None
        try:
            return Credentials.from_authorized_user_file(
                str(self.token_file),
                self.scopes,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Could not load token file (%s); will re-authorize",
                type(exc).__name__,
            )
            return None

    def _save_token(self, creds: Credentials) -> None:
        self.token_file.parent.mkdir(parents=True, exist_ok=True)
        self.token_file.write_text(creds.to_json(), encoding="utf-8")
        try:
            self.token_file.chmod(0o600)
        except OSError:
            # Best-effort permissions; some filesystems ignore chmod.
            pass


def get_auth_provider(settings: Settings | None = None) -> AuthProvider:
    """Return the default auth provider (local OAuth for Stage 2)."""
    settings = settings or load_settings()
    return LocalOAuthProvider.from_settings(settings)


def get_credentials(settings: Settings | None = None) -> Credentials:
    """Convenience: credentials from the default local OAuth provider."""
    return get_auth_provider(settings).get_credentials()


def authorize(settings: Settings | None = None) -> Credentials:
    """Convenience: interactive authorize via the default local provider."""
    return get_auth_provider(settings).authorize()
