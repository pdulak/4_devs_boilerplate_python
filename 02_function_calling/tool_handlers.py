import math
import re
from datetime import datetime, timezone
from typing import Any


def get_current_datetime() -> str:
    return datetime.now(timezone.utc).isoformat()


_MATH_NAMES = {name for name in dir(math) if not name.startswith("_")}
_SAFE_EXPR = re.compile(r"^[\d\s\+\-\*\*\/\(\)\.\,e]+$", re.IGNORECASE)
_MATH_CALL = re.compile(r"\b([a-z_][a-z0-9_]*)\s*\(", re.IGNORECASE)


def calculate(expression: str) -> str:
    # Check that all named identifiers in the expression are known math functions
    for name in _MATH_CALL.findall(expression):
        if name.lower() not in _MATH_NAMES:
            return f"Error: unknown function '{name}'"
    stripped = _MATH_CALL.sub("(", expression)
    if not _SAFE_EXPR.match(stripped):
        return "Error: expression contains invalid characters"
    try:
        safe_namespace = {name: getattr(math, name) for name in _MATH_NAMES}
        result = eval(expression, {"__builtins__": {}}, safe_namespace)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def get_weather(city: str) -> str:
    # Simulated weather data
    simulated = {
        "london": "Overcast, 14°C, humidity 82%, wind 20 km/h",
        "warsaw": "Partly cloudy, 8°C, humidity 65%, wind 15 km/h",
        "new york": "Sunny, 22°C, humidity 45%, wind 10 km/h",
        "tokyo": "Rainy, 18°C, humidity 90%, wind 25 km/h",
    }
    report = simulated.get(city.lower(), f"Sunny, 20°C, humidity 55%, wind 12 km/h")
    return f"Weather in {city}: {report}"


def execute_tool(name: str, args: dict[str, Any]) -> str:
    if name == "get_current_datetime":
        return get_current_datetime()
    elif name == "calculate":
        return calculate(args.get("expression", ""))
    elif name == "get_weather":
        return get_weather(args.get("city", ""))
    else:
        return f"Error: unknown tool '{name}'"
