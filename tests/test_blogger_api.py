"""Tests for BloggerClient with a mocked Google discovery service."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from blogger_mcp.blogger_api import BloggerClient, map_http_error
from blogger_mcp.exceptions import (
    BloggerAPIError,
    NetworkError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from tests.conftest import make_http_error


def _request(result: dict | None = None, error: Exception | None = None) -> MagicMock:
    req = MagicMock()
    if error is not None:
        req.execute.side_effect = error
    else:
        req.execute.return_value = result if result is not None else {}
    return req


def _client_with_service() -> tuple[BloggerClient, MagicMock]:
    service = MagicMock()
    client = BloggerClient(credentials=MagicMock(), service=service)
    return client, service


def test_list_blogs_success() -> None:
    client, service = _client_with_service()
    service.blogs.return_value.listByUser.return_value = _request(
        {"items": [{"id": "1", "name": "Demo", "url": "https://example.blogspot.com/"}]}
    )
    blogs = client.list_blogs()
    assert len(blogs) == 1
    assert blogs[0].id == "1"
    assert blogs[0].name == "Demo"
    service.blogs.return_value.listByUser.assert_called_once_with(userId="self")


def test_get_post_success() -> None:
    client, service = _client_with_service()
    service.posts.return_value.get.return_value = _request(
        {
            "id": "p1",
            "title": "Hello",
            "blog": {"id": "b1"},
            "labels": ["a"],
            "status": "LIVE",
        }
    )
    post = client.get_post("b1", "p1")
    assert post.id == "p1"
    assert post.blog_id == "b1"
    assert post.labels == ["a"]
    service.posts.return_value.get.assert_called_once_with(blogId="b1", postId="p1", view="ADMIN")


def test_get_post_falls_back_to_draft_listing() -> None:
    client, service = _client_with_service()
    service.posts.return_value.get.return_value = _request(
        error=make_http_error(404, "Post not found", reason="notFound")
    )
    service.posts.return_value.list.return_value = _request(
        {
            "items": [
                {
                    "id": "draft-1",
                    "title": "Draft",
                    "status": "DRAFT",
                    "blog": {"id": "b1"},
                }
            ]
        }
    )

    post = client.get_post("b1", "draft-1")
    assert post.id == "draft-1"
    assert post.status == "DRAFT"
    service.posts.return_value.list.assert_called_once_with(
        blogId="b1",
        status="draft",
        fetchBodies=True,
        pageToken=None,
        maxResults=100,
        view="ADMIN",
    )


def test_get_post_not_found_message_explains_draft_limitation() -> None:
    client, service = _client_with_service()
    service.posts.return_value.get.return_value = _request(
        error=make_http_error(404, "Post not found", reason="notFound")
    )
    service.posts.return_value.list.return_value = _request({"items": []})

    with pytest.raises(NotFoundError, match="Draft or scheduled posts may be unreadable by ID"):
        client.get_post("b1", "missing-draft")


def test_invalid_ids_raise_validation_error() -> None:
    client, _service = _client_with_service()
    with pytest.raises(ValidationError):
        client.get_post("", "p1")
    with pytest.raises(ValidationError):
        client.get_post("b1", "  ")
    with pytest.raises(ValidationError):
        client.list_blogs("")


def test_not_found_mapped() -> None:
    client, service = _client_with_service()
    service.posts.return_value.get.return_value = _request(
        error=make_http_error(404, "Post not found", reason="notFound")
    )
    service.posts.return_value.list.return_value = _request({"items": []})
    with pytest.raises(NotFoundError):
        client.get_post("b1", "missing")


def test_rate_limit_mapped() -> None:
    client, service = _client_with_service()
    service.blogs.return_value.listByUser.return_value = _request(
        error=make_http_error(403, "Quota", reason="rateLimitExceeded")
    )
    with pytest.raises(RateLimitError):
        client.list_blogs()


def test_generic_api_error_mapped() -> None:
    err = make_http_error(500, "boom", reason="internalError")
    mapped = map_http_error(err)
    assert isinstance(mapped, BloggerAPIError)
    assert mapped.status_code == 500


def test_network_error_on_timeout() -> None:
    client, service = _client_with_service()
    service.blogs.return_value.get.return_value = _request(error=TimeoutError("slow"))
    with pytest.raises(NetworkError):
        client.get_blog("b1")


def test_insert_post_defaults_to_draft() -> None:
    client, service = _client_with_service()
    service.posts.return_value.insert.return_value = _request(
        {"id": "p2", "title": "Draft", "status": "DRAFT", "blog": {"id": "b1"}}
    )
    post = client.insert_post("b1", {"title": "Draft", "content": "<p>x</p>"})
    assert post.id == "p2"
    service.posts.return_value.insert.assert_called_once()
    kwargs = service.posts.return_value.insert.call_args.kwargs
    assert kwargs["isDraft"] is True


def test_search_posts() -> None:
    client, service = _client_with_service()
    service.posts.return_value.search.return_value = _request(
        {"items": [{"id": "p9", "title": "Match", "blog": {"id": "b1"}}]}
    )
    posts = client.search_posts("b1", "Match")
    assert posts[0].id == "p9"


def test_list_labels_aggregates_from_posts() -> None:
    client, _service = _client_with_service()

    def _fake_list(
        blog_id: str,
        *,
        status: str | None = None,
        max_results: int | None = None,
        page_token: str | None = None,
        labels: str | None = None,
        fetch_bodies: bool = True,
    ):
        from blogger_mcp.models import Post

        if status == "live":
            return [Post(id="1", labels=["a", "b"])], None
        if status == "draft":
            return [Post(id="2", labels=["b", "c"])], None
        return [], None

    client.list_posts = _fake_list  # type: ignore[method-assign]
    assert client.list_labels("b1") == ["a", "b", "c"]


def test_list_pages_and_comments() -> None:
    client, service = _client_with_service()
    service.pages.return_value.list.return_value = _request(
        {"items": [{"id": "page1", "title": "About", "blog": {"id": "b1"}}]}
    )
    service.comments.return_value.list.return_value = _request(
        {
            "items": [
                {
                    "id": "c1",
                    "content": "Hi",
                    "post": {"id": "p1"},
                    "blog": {"id": "b1"},
                }
            ]
        }
    )
    pages = client.list_pages("b1")
    comments, token = client.list_comments("b1", "p1")
    assert pages[0].id == "page1"
    assert comments[0].id == "c1"
    assert token is None


def test_approve_and_delete_comment() -> None:
    client, service = _client_with_service()
    service.comments.return_value.approve.return_value = _request(
        {"id": "c1", "status": "live", "post": {"id": "p1"}, "blog": {"id": "b1"}}
    )
    service.comments.return_value.delete.return_value = _request({})
    comment = client.approve_comment("b1", "p1", "c1")
    assert comment.id == "c1"
    client.delete_comment("b1", "p1", "c1")
    service.comments.return_value.delete.assert_called_once()
