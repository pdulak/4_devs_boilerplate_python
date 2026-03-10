from datetime import datetime, timezone
from typing import Any


def get_current_datetime() -> str:
    return datetime.now(timezone.utc).isoformat()


def track_package(tracking_number: str) -> str:
    simulated = {
        "PKG123": "In transit - expected delivery: tomorrow by 5 PM",
        "PKG456": "Delivered - signed by J. Smith on 2024-01-15 at 2:34 PM",
        "PKG789": "Processing at sorting facility",
    }
    status = simulated.get(
        tracking_number.upper(),
        f"Package {tracking_number} not found. Please verify the tracking number.",
    )
    return status


def search_knowledge_base(query: str) -> str:
    # Simulated KB responses
    keywords = {
        "return": "Our return policy allows returns within 30 days of purchase. Items must be in original condition.",
        "refund": "Refunds are processed within 5-7 business days after we receive the returned item.",
        "shipping": "Standard shipping takes 3-5 business days. Express shipping (1-2 days) is available for an additional fee.",
        "hours": "Customer support is available Monday-Friday, 9 AM - 6 PM EST.",
        "contact": "You can reach us at support@example.com or call 1-800-EXAMPLE.",
    }
    query_lower = query.lower()
    for keyword, answer in keywords.items():
        if keyword in query_lower:
            return answer
    return "No specific information found for that query. Please contact support at support@example.com."


def execute_tool(name: str, args: dict[str, Any]) -> str:
    if name == "get_current_datetime":
        return get_current_datetime()
    elif name == "track_package":
        return track_package(args.get("tracking_number", ""))
    elif name == "search_knowledge_base":
        return search_knowledge_base(args.get("query", ""))
    else:
        return f"Error: unknown tool '{name}'"
