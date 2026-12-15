"""Core wire envelopes. Types document the observed protocol, not runtime validation."""
from typing import Any, TypedDict


class EnqueueResponse(TypedDict, total=False):
    task_id: str


class TaskResponse(TypedDict, total=False):
    status: str
    data: dict[str, Any]
    items: list[dict[str, Any]]
    error: str
    message: str
    stage: str | None
    attempt: int | None
    reason: str | None


class ResolveResponse(TypedDict, total=False):
    url: str
