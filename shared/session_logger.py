import json
import os
from datetime import datetime, timezone
from typing import Any

from shared.types import LLMMessage, SessionLog

_LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")


def _ensure_logs_dir() -> None:
    os.makedirs(_LOGS_DIR, exist_ok=True)


class Session:
    def __init__(self, project: str, model: str) -> None:
        self._data: SessionLog = {
            "project": project,
            "model": model,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "messages": [],
            "metadata": {},
        }
        self._filename = f"{project}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"

    def add_message(self, message: LLMMessage) -> None:
        self._data["messages"].append(message)
        self._save()

    def set_metadata(self, key: str, value: Any) -> None:
        self._data["metadata"][key] = value
        self._save()

    def _save(self) -> None:
        _ensure_logs_dir()
        path = os.path.join(_LOGS_DIR, self._filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    @property
    def messages(self) -> list[LLMMessage]:
        return self._data["messages"]


def create_session(project: str, model: str) -> Session:
    return Session(project, model)
