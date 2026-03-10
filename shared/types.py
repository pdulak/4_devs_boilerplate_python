from typing import Any, Optional
from typing_extensions import TypedDict


class LLMMessage(TypedDict, total=False):
    role: str
    content: str


class ToolCall(TypedDict):
    id: str
    type: str
    function: dict[str, Any]


class ToolDefinition(TypedDict):
    type: str
    function: dict[str, Any]


class SessionLog(TypedDict):
    project: str
    model: str
    created_at: str
    messages: list[LLMMessage]
    metadata: dict[str, Any]
