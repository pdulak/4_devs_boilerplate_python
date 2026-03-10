import os
from rich.console import Console

_console = Console()

_LEVELS = {"debug": 0, "info": 1, "warn": 2, "error": 3}
_LOG_LEVEL = _LEVELS.get(os.getenv("LOG_LEVEL", "info").lower(), 1)


def _should_log(level: str) -> bool:
    return _LEVELS.get(level, 0) >= _LOG_LEVEL


class Logger:
    def info(self, msg: str) -> None:
        if _should_log("info"):
            _console.print(f"[bold cyan][INFO][/bold cyan] {msg}")

    def success(self, msg: str) -> None:
        if _should_log("info"):
            _console.print(f"[bold green][OK][/bold green] {msg}")

    def warn(self, msg: str) -> None:
        if _should_log("warn"):
            _console.print(f"[bold yellow][WARN][/bold yellow] {msg}")

    def error(self, msg: str) -> None:
        if _should_log("error"):
            _console.print(f"[bold red][ERROR][/bold red] {msg}")

    def debug(self, msg: str) -> None:
        if _should_log("debug"):
            _console.print(f"[dim][DEBUG][/dim] {msg}")

    def llm(self, msg: str) -> None:
        if _should_log("info"):
            _console.print(f"[bold magenta][LLM][/bold magenta] {msg}")

    def tool(self, msg: str) -> None:
        if _should_log("info"):
            _console.print(f"[bold blue][TOOL][/bold blue] {msg}")


logger = Logger()
