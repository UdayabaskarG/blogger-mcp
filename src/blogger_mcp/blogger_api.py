"""Thin client wrapping the official Google Blogger API v3.

Only documented Blogger API v3 methods are exposed. Google errors are mapped
to project exceptions without leaking secrets or raw credential material.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from google.auth.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from blogger_mcp.auth import get_credentials
from blogger_mcp.exceptions import (
    BloggerAPIError,
    NetworkError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from blogger_mcp.models import Blog, Comment, Page, Post

logger = logging.getLogger(__name__)

API_SERVICE = "blogger"
API_VERSION = "v3"


def _require_id(name: str, value: str | None) -> str:
    if value is None or not str(value).strip():
        raise ValidationError(f"{name} is required")
    return str(value).strip()


def _safe_error_message(error: HttpError) -> str:
    """Extract a short, non-secret message from an HttpError."""
    status = getattr(error.resp, "status", None)
    reason = None
    detail = None
    try:
        raw = error.content
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw else {}
        err = payload.get("error") or {}
        detail = err.get("message")
        errors = err.get("errors") or []
        if errors and isinstance(errors[0], dict):
            reason = errors[0].get("reason")
    except (TypeError, ValueError, json.JSONDecodeError):
        detail = None

    parts = [f"Blogger API error (HTTP {status})"]
    if reason:
        parts.append(f"reason={reason}")
    if detail:
        # Truncate; never echo large bodies that might contain sensitive data.
        parts.append(detail[:200])
    return ": ".join(parts) if len(parts) > 1 else parts[0]


def map_http_error(error: HttpError) -> BloggerAPIError:
    """Map a googleapiclient HttpError to a blogger-mcp exception."""
    status = int(getattr(error.resp, "status", 0) or 0)
    message = _safe_error_message(error)
    reason = None
    try:
        raw = error.content
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw else {}
        errors = (payload.get("error") or {}).get("errors") or []
        if errors and isinstance(errors[0], dict):
            reason = errors[0].get("reason")
    except (TypeError, ValueError, json.JSONDecodeError):
        reason = None

    if status == 404:
        return NotFoundError(message)
    rate_limited = status == 429 or (
        status == 403 and reason in {"rateLimitExceeded", "userRateLimitExceeded"}
    )
    if rate_limited:
        return RateLimitError(message, status_code=status)
    if status == 403 and reason in {"notFound", "backendError"}:
        # Some Blogger not-found cases surface as 403.
        if reason == "notFound":
            return NotFoundError(message)
    return BloggerAPIError(message, status_code=status, reason=reason)


class BloggerClient:
    """Client for Google Blogger API v3 operations."""

    def __init__(
        self,
        credentials: Credentials | None = None,
        *,
        service: Any | None = None,
    ) -> None:
        self._credentials = credentials
        self._service = service

    @classmethod
    def from_default_auth(cls) -> BloggerClient:
        """Build a client using the default local OAuth provider."""
        return cls(credentials=get_credentials())

    def build_service(self) -> Any:
        """Build and cache the Blogger API discovery service."""
        if self._service is not None:
            return self._service
        if self._credentials is None:
            self._credentials = get_credentials()
        try:
            self._service = build(
                API_SERVICE,
                API_VERSION,
                credentials=self._credentials,
                cache_discovery=False,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed to build Blogger service: %s", type(exc).__name__)
            raise NetworkError("Failed to initialize Blogger API client") from exc
        return self._service

    def _execute(self, request: Any) -> dict:
        try:
            result = request.execute()
        except HttpError as exc:
            mapped = map_http_error(exc)
            logger.error("%s", mapped)
            raise mapped from exc
        except (TimeoutError, ConnectionError, OSError) as exc:
            raise NetworkError(f"Network error calling Blogger API: {type(exc).__name__}") from exc
        except Exception as exc:  # noqa: BLE001
            # googleapiclient may raise httplib2 / urllib3 errors as generic Exception subclasses.
            name = type(exc).__name__
            if "Http" in name or "Timeout" in name or "Connection" in name:
                raise NetworkError(f"Network error calling Blogger API: {name}") from exc
            raise
        return result if isinstance(result, dict) else {}

    # --- Blogs -----------------------------------------------------------------

    def list_blogs(self, user_id: str = "self") -> list[Blog]:
        """Blogs.listByUser — list blogs for a user (default: authenticated self)."""
        user_id = _require_id("user_id", user_id)
        service = self.build_service()
        data = self._execute(service.blogs().listByUser(userId=user_id))
        return [Blog.from_api(item) for item in data.get("items") or []]

    def get_blog(self, blog_id: str) -> Blog:
        """Blogs.get — retrieve a blog by ID."""
        blog_id = _require_id("blog_id", blog_id)
        service = self.build_service()
        data = self._execute(service.blogs().get(blogId=blog_id))
        return Blog.from_api(data)

    def get_blog_by_url(self, url: str) -> Blog:
        """Blogs.getByUrl — retrieve a blog by its public URL."""
        url = _require_id("url", url)
        service = self.build_service()
        data = self._execute(service.blogs().getByUrl(url=url))
        return Blog.from_api(data)

    # --- Posts -----------------------------------------------------------------

    def list_posts(
        self,
        blog_id: str,
        *,
        status: str | None = None,
        max_results: int | None = None,
        page_token: str | None = None,
        labels: str | None = None,
        fetch_bodies: bool = True,
    ) -> tuple[list[Post], str | None]:
        """Posts.list — returns (posts, next_page_token)."""
        blog_id = _require_id("blog_id", blog_id)
        kwargs: dict[str, Any] = {"blogId": blog_id, "fetchBodies": fetch_bodies}
        if status is not None:
            kwargs["status"] = status
        if max_results is not None:
            kwargs["maxResults"] = max_results
        if page_token is not None:
            kwargs["pageToken"] = page_token
        if labels is not None:
            kwargs["labels"] = labels
        service = self.build_service()
        data = self._execute(service.posts().list(**kwargs))
        posts = [Post.from_api(item) for item in data.get("items") or []]
        return posts, data.get("nextPageToken")

    def _find_post_via_list(self, blog_id: str, post_id: str) -> Post | None:
        """Best-effort fallback when ``Posts.get`` cannot retrieve unpublished posts.

        Blogger's API documents ``view=ADMIN`` for ``Posts.get``, but draft or
        scheduled posts may still return 404 in practice. In that case, page
        through status-scoped ``Posts.list`` responses and match by ID.
        """
        service = self.build_service()
        for status in ("draft", "scheduled", "live"):
            page_token: str | None = None
            for _ in range(20):
                data = self._execute(
                    service.posts().list(
                        blogId=blog_id,
                        status=status,
                        fetchBodies=True,
                        pageToken=page_token,
                        maxResults=100,
                        view="ADMIN",
                    )
                )
                for item in data.get("items") or []:
                    if item.get("id") == post_id:
                        return Post.from_api(item)
                page_token = data.get("nextPageToken")
                if not page_token:
                    break
        return None

    def get_post(self, blog_id: str, post_id: str) -> Post:
        """Posts.get, with a draft/scheduled fallback via ``Posts.list``."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        service = self.build_service()
        try:
            data = self._execute(service.posts().get(blogId=blog_id, postId=post_id, view="ADMIN"))
        except NotFoundError as exc:
            fallback = self._find_post_via_list(blog_id, post_id)
            if fallback is not None:
                return fallback
            raise NotFoundError(
                f"{exc}. Blogger did not return post {post_id!r} via Posts.get or status-scoped "
                "Posts.list (draft/scheduled/live). Draft or scheduled posts may be unreadable "
                "by ID for this blog/API combination."
            ) from exc
        return Post.from_api(data)

    def search_posts(self, blog_id: str, query: str) -> list[Post]:
        """Posts.search."""
        blog_id = _require_id("blog_id", blog_id)
        query = _require_id("query", query)
        service = self.build_service()
        data = self._execute(service.posts().search(blogId=blog_id, q=query))
        return [Post.from_api(item) for item in data.get("items") or []]

    def list_labels(self, blog_id: str, *, max_pages_per_status: int = 20) -> list[str]:
        """Collect unique post labels for a blog.

        Blogger API v3 has no Labels resource; labels live on posts
        (Posts.list ``labels`` field). We page through live, draft, and
        scheduled posts with ``fetchBodies=false``.
        """
        blog_id = _require_id("blog_id", blog_id)
        found: set[str] = set()
        for status in ("live", "draft", "scheduled"):
            page_token: str | None = None
            for _ in range(max_pages_per_status):
                posts, page_token = self.list_posts(
                    blog_id,
                    status=status,
                    max_results=100,
                    page_token=page_token,
                    fetch_bodies=False,
                )
                for post in posts:
                    found.update(label for label in post.labels if label)
                if not page_token:
                    break
        return sorted(found)

    def insert_post(
        self,
        blog_id: str,
        body: dict[str, Any],
        *,
        is_draft: bool = True,
    ) -> Post:
        """Posts.insert — drafts by default (``isDraft=True``)."""
        blog_id = _require_id("blog_id", blog_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("post body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.posts().insert(blogId=blog_id, body=body, isDraft=is_draft))
        return Post.from_api(data)

    def update_post(self, blog_id: str, post_id: str, body: dict[str, Any]) -> Post:
        """Posts.update (full replace)."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("post body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.posts().update(blogId=blog_id, postId=post_id, body=body))
        return Post.from_api(data)

    def patch_post(self, blog_id: str, post_id: str, body: dict[str, Any]) -> Post:
        """Posts.patch (partial update)."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("post body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.posts().patch(blogId=blog_id, postId=post_id, body=body))
        return Post.from_api(data)

    def delete_post(self, blog_id: str, post_id: str) -> None:
        """Posts.delete."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        service = self.build_service()
        self._execute(service.posts().delete(blogId=blog_id, postId=post_id))

    def publish_post(
        self,
        blog_id: str,
        post_id: str,
        *,
        publish_date: str | None = None,
    ) -> Post:
        """Posts.publish — publish a draft (or schedule via ``publishDate``)."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        kwargs: dict[str, Any] = {"blogId": blog_id, "postId": post_id}
        if publish_date is not None:
            kwargs["publishDate"] = publish_date
        service = self.build_service()
        data = self._execute(service.posts().publish(**kwargs))
        return Post.from_api(data)

    def revert_post(self, blog_id: str, post_id: str) -> Post:
        """Posts.revert — move a live/scheduled post back to draft."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        service = self.build_service()
        data = self._execute(service.posts().revert(blogId=blog_id, postId=post_id))
        return Post.from_api(data)

    # --- Pages -----------------------------------------------------------------

    def list_pages(
        self,
        blog_id: str,
        *,
        status: str | None = None,
        fetch_bodies: bool = True,
    ) -> list[Page]:
        """Pages.list."""
        blog_id = _require_id("blog_id", blog_id)
        kwargs: dict[str, Any] = {"blogId": blog_id, "fetchBodies": fetch_bodies}
        if status is not None:
            kwargs["status"] = status
        service = self.build_service()
        data = self._execute(service.pages().list(**kwargs))
        return [Page.from_api(item) for item in data.get("items") or []]

    def get_page(self, blog_id: str, page_id: str) -> Page:
        """Pages.get."""
        blog_id = _require_id("blog_id", blog_id)
        page_id = _require_id("page_id", page_id)
        service = self.build_service()
        data = self._execute(service.pages().get(blogId=blog_id, pageId=page_id))
        return Page.from_api(data)

    def insert_page(self, blog_id: str, body: dict[str, Any], *, is_draft: bool = True) -> Page:
        """Pages.insert — drafts by default when the API accepts ``isDraft``."""
        blog_id = _require_id("blog_id", blog_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("page body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.pages().insert(blogId=blog_id, body=body, isDraft=is_draft))
        return Page.from_api(data)

    def update_page(self, blog_id: str, page_id: str, body: dict[str, Any]) -> Page:
        """Pages.update."""
        blog_id = _require_id("blog_id", blog_id)
        page_id = _require_id("page_id", page_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("page body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.pages().update(blogId=blog_id, pageId=page_id, body=body))
        return Page.from_api(data)

    def patch_page(self, blog_id: str, page_id: str, body: dict[str, Any]) -> Page:
        """Pages.patch."""
        blog_id = _require_id("blog_id", blog_id)
        page_id = _require_id("page_id", page_id)
        if not isinstance(body, dict) or not body:
            raise ValidationError("page body must be a non-empty dict")
        service = self.build_service()
        data = self._execute(service.pages().patch(blogId=blog_id, pageId=page_id, body=body))
        return Page.from_api(data)

    def delete_page(self, blog_id: str, page_id: str) -> None:
        """Pages.delete."""
        blog_id = _require_id("blog_id", blog_id)
        page_id = _require_id("page_id", page_id)
        service = self.build_service()
        self._execute(service.pages().delete(blogId=blog_id, pageId=page_id))

    # --- Comments --------------------------------------------------------------

    def list_comments(
        self,
        blog_id: str,
        post_id: str,
        *,
        max_results: int | None = None,
        page_token: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Comment], str | None]:
        """Comments.list."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        kwargs: dict[str, Any] = {"blogId": blog_id, "postId": post_id}
        if max_results is not None:
            kwargs["maxResults"] = max_results
        if page_token is not None:
            kwargs["pageToken"] = page_token
        if status is not None:
            kwargs["status"] = status
        service = self.build_service()
        data = self._execute(service.comments().list(**kwargs))
        comments = [Comment.from_api(item) for item in data.get("items") or []]
        return comments, data.get("nextPageToken")

    def list_comments_by_blog(
        self,
        blog_id: str,
        *,
        max_results: int | None = None,
        page_token: str | None = None,
    ) -> tuple[list[Comment], str | None]:
        """Comments.listByBlog."""
        blog_id = _require_id("blog_id", blog_id)
        kwargs: dict[str, Any] = {"blogId": blog_id}
        if max_results is not None:
            kwargs["maxResults"] = max_results
        if page_token is not None:
            kwargs["pageToken"] = page_token
        service = self.build_service()
        data = self._execute(service.comments().listByBlog(**kwargs))
        comments = [Comment.from_api(item) for item in data.get("items") or []]
        return comments, data.get("nextPageToken")

    def get_comment(self, blog_id: str, post_id: str, comment_id: str) -> Comment:
        """Comments.get."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        comment_id = _require_id("comment_id", comment_id)
        service = self.build_service()
        data = self._execute(
            service.comments().get(blogId=blog_id, postId=post_id, commentId=comment_id)
        )
        return Comment.from_api(data)

    def approve_comment(self, blog_id: str, post_id: str, comment_id: str) -> Comment:
        """Comments.approve — mark a comment as not spam."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        comment_id = _require_id("comment_id", comment_id)
        service = self.build_service()
        data = self._execute(
            service.comments().approve(blogId=blog_id, postId=post_id, commentId=comment_id)
        )
        return Comment.from_api(data)

    def mark_comment_as_spam(self, blog_id: str, post_id: str, comment_id: str) -> Comment:
        """Comments.markAsSpam."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        comment_id = _require_id("comment_id", comment_id)
        service = self.build_service()
        data = self._execute(
            service.comments().markAsSpam(blogId=blog_id, postId=post_id, commentId=comment_id)
        )
        return Comment.from_api(data)

    def delete_comment(self, blog_id: str, post_id: str, comment_id: str) -> None:
        """Comments.delete."""
        blog_id = _require_id("blog_id", blog_id)
        post_id = _require_id("post_id", post_id)
        comment_id = _require_id("comment_id", comment_id)
        service = self.build_service()
        self._execute(
            service.comments().delete(blogId=blog_id, postId=post_id, commentId=comment_id)
        )
