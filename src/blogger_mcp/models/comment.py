"""Comment resource model (Stage 1 stub)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Comment(BaseModel):
    """Minimal representation of a Blogger comment."""

    id: str = Field(description="Blogger comment ID")
    post_id: str | None = Field(default=None, description="Parent post ID")
    blog_id: str | None = Field(default=None, description="Parent blog ID")
    content: str | None = Field(default=None, description="Comment body")
    status: str | None = Field(default=None, description="Comment moderation status")
