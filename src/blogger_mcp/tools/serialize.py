"""Serialize Pydantic models to MCP-friendly JSON dicts."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


def model_to_dict(model: BaseModel) -> dict[str, Any]:
    """Dump a resource model for tool responses (aliases, JSON-safe)."""
    return model.model_dump(mode="json", by_alias=True)
