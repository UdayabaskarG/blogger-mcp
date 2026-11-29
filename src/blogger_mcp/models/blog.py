"""Blog resource model (Stage 1 stub)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Blog(BaseModel):
    """Minimal representation of a Blogger blog."""

    id: str = Field(description="Blogger blog ID")
    name: str | None = Field(default=None, description="Blog display name")
    url: str | None = Field(default=None, description="Public blog URL")
