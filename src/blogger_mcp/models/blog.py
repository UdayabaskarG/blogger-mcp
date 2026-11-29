"""Blog resource model aligned with Blogger API v3 fields we expose."""

from __future__ import annotations

from pydantic import BaseModel, Field


class BlogLocale(BaseModel):
    """Locale block from a blogs resource."""

    language: str | None = None
    country: str | None = None
    variant: str | None = None


class Blog(BaseModel):
    """Blogger blog resource (subset of documented fields)."""

    id: str = Field(description="Blogger blog ID")
    kind: str | None = Field(default=None, description="Always blogger#blog when set")
    name: str | None = Field(default=None, description="Blog display name")
    description: str | None = None
    url: str | None = Field(default=None, description="Public blog URL")
    self_link: str | None = Field(default=None, alias="selfLink")
    published: str | None = None
    updated: str | None = None
    locale: BlogLocale | None = None

    model_config = {"populate_by_name": True}

    @classmethod
    def from_api(cls, data: dict) -> Blog:
        """Build a Blog from a raw Blogger API blogs resource dict."""
        return cls.model_validate(data)
