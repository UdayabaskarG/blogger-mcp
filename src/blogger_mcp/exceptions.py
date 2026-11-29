"""Custom exceptions for blogger-mcp."""

from __future__ import annotations


class BloggerMCPError(Exception):
    """Base exception for all blogger-mcp errors."""


class AuthenticationError(BloggerMCPError):
    """Raised when OAuth authentication fails or credentials are missing."""


class ConfigurationError(BloggerMCPError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(BloggerMCPError):
    """Raised when caller input fails validation before an API call."""


class NotFoundError(BloggerMCPError):
    """Raised when a Blogger resource does not exist."""

    def __init__(self, message: str, *, resource: str | None = None) -> None:
        super().__init__(message)
        self.resource = resource


class RateLimitError(BloggerMCPError):
    """Raised when the Blogger API rate-limits the client (HTTP 403/429)."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class NetworkError(BloggerMCPError):
    """Raised when a network/transport failure prevents an API call."""


class BloggerAPIError(BloggerMCPError):
    """Raised when the Google Blogger API returns an unexpected error."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        reason: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.reason = reason


class ConfirmationRequiredError(BloggerMCPError):
    """Raised when a destructive action needs explicit user confirmation."""
