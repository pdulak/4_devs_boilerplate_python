import threading
from typing import Any

_sessions: dict[str, list[dict[str, Any]]] = {}
_lock = threading.Lock()


def get_or_create_session(session_id: str, system_prompt: str) -> list[dict[str, Any]]:
    with _lock:
        if session_id not in _sessions:
            _sessions[session_id] = [{"role": "system", "content": system_prompt}]
        return _sessions[session_id]


def clear_session(session_id: str) -> None:
    with _lock:
        _sessions.pop(session_id, None)
