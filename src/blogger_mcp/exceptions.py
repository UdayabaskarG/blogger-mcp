"""Custom exceptions for blogger-mcp."""


class BloggerMCPError(Exception):
    """Base exception for all blogger-mcp errors."""


class AuthenticationError(BloggerMCPError):
    """Raised when OAuth authentication fails or credentials are missing."""


class ConfigurationError(BloggerMCPError):
    """Raised when required configuration is missing or invalid."""


class BloggerAPIError(BloggerMCPError):
    """Raised when the Google Blogger API returns an error."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class ConfirmationRequiredError(BloggerMCPError):
    """Raised when a destructive action needs explicit user confirmation."""
