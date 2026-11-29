"""Page resource model aligned with Blogger API v3 fields we expose."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PageBlogRef(BaseModel):
    id: str | None = None


class Page(BaseModel):
    """Blogger page resource (subset of documented fields)."""

    id: str = Field(description="Blogger page ID")
    kind: str | None = None
    blog: PageBlogRef | None = None
    blog_id: str | None = None
    title: str | None = None
    content: str | None = None
    status: str | None = Field(default=None, description="LIVE | DRAFT")
    url: str | None = None
    self_link: str | None = Field(default=None, alias="selfLink")
    published: str | None = None
    updated: str | None = None

    model_config = {"populate_by_name": True}

    @classmethod
    def from_api(cls, data: dict) -> Page:
        """Build a Page from a raw Blogger API pages resource dict."""
        payload = dict(data)
        blog = payload.get("blog") or {}
        if "blog_id" not in payload and isinstance(blog, dict):
            payload["blog_id"] = blog.get("id")
        return cls.model_validate(payload)
