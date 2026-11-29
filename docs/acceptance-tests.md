# Acceptance test matrix (mocked)

| Area | Covered by | Notes |
|------|------------|-------|
| OAuth success / refresh / failure | `tests/test_auth.py` | No real credentials |
| List blogs / get blog | `tests/test_blogs.py`, MCP suite | |
| List/get/create draft/update/publish/delete posts | `tests/test_posts.py`, MCP suite | Drafts by default |
| Invalid blog/post IDs | `tests/test_blogger_api.py`, MCP suite | Validation / ToolError |
| Rate limit / network errors | client + tool + MCP suites | |
| Confirm gates (publish/delete) | posts/pages/comments + MCP suite | `confirm=true` required |
| MCP discovery (all tools) | `tests/test_mcp_discovery_execution.py` | `list_tools` == `ALL_TOOL_NAMES` |
| MCP execution happy paths | `tests/test_mcp_discovery_execution.py` | FastMCP `call_tool` |
| HTTP auth rejection | `tests/test_transport.py` | Missing/bad bearer → 401 |
| Pages / comments / labels / search | dedicated unit tests + MCP suite | |

Live Blogger checks are **optional** and documented in [integration-testing.md](integration-testing.md) — not run in CI.
