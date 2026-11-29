"""Comment resource model aligned with Blogger API v3 fields we expose."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CommentAuthor(BaseModel):
    """Author block from a comments resource."""

    id: str | None = None
    display_name: str | None = Field(default=None, alias="displayName")
    url: str | None = None

    model_config = {"populate_by_name": True}


class CommentPostRef(BaseModel):
    id: str | None = None


class CommentBlogRef(BaseModel):
    id: str | None = None


class Comment(BaseModel):
    """Blogger comment resource (subset of documented fields)."""

    id: str = Field(description="Blogger comment ID")
    kind: str | None = None
    post: CommentPostRef | None = None
    blog: CommentBlogRef | None = None
    post_id: str | None = None
    blog_id: str | None = None
    content: str | None = None
    status: str | None = Field(
        default=None,
        description="Comment status such as live, emptied, pending, spam",
    )
    published: str | None = None
    updated: str | None = None
    self_link: str | None = Field(default=None, alias="selfLink")
    author: CommentAuthor | None = None

    model_config = {"populate_by_name": True}

    @classmethod
    def from_api(cls, data: dict) -> Comment:
        """Build a Comment from a raw Blogger API comments resource dict."""
        payload = dict(data)
        post = payload.get("post") or {}
        blog = payload.get("blog") or {}
        if "post_id" not in payload and isinstance(post, dict):
            payload["post_id"] = post.get("id")
        if "blog_id" not in payload and isinstance(blog, dict):
            payload["blog_id"] = blog.get("id")
        return cls.model_validate(payload)
