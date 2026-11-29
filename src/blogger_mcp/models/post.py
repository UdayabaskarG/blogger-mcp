"""Post resource model (Stage 1 stub)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Post(BaseModel):
    """Minimal representation of a Blogger post."""

    id: str = Field(description="Blogger post ID")
    blog_id: str | None = Field(default=None, description="Parent blog ID")
    title: str | None = Field(default=None, description="Post title")
    content: str | None = Field(default=None, description="Post HTML content")
    status: str | None = Field(default=None, description="draft | live | scheduled")
    url: str | None = Field(default=None, description="Public post URL")
    labels: list[str] = Field(default_factory=list, description="Post labels")
