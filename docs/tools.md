# MCP tools

Tools map 1:1 to [Blogger API v3](https://developers.google.com/blogger/docs/3.0/reference) methods unless noted.

## Confirm gates

These require `confirm=true` or they refuse:

- `blogger_publish_post`
- `blogger_delete_post`
- `blogger_delete_page`
- `blogger_delete_comment`

Creates (`blogger_create_post`, `blogger_create_page`) always use `isDraft=true`.

## Labels

There is **no Labels resource** in Blogger API v3. `blogger_list_labels` aggregates unique `labels` fields from `Posts.list` (live, draft, and scheduled).

## Comment methods not exposed as MCP tools

Still present on the API / client for later use, but not registered in Stage 4:

| API method | Why omitted from MCP surface |
|------------|------------------------------|
| `Comments.listByBlog` | Cross-post listing; Stage 4 focuses on per-post `Comments.list` |
| `Comments.markAsSpam` | Available via client; not in Stage 4 tool list |
| `Comments.removeContent` | Available via client; not in Stage 4 tool list |

`Comments.approve` **is** exposed as `blogger_approve_comment` (marks a comment as not spam).
