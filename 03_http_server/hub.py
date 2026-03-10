import os
import httpx
from shared.logger import logger


def register_server(server_url: str, session_id: str, task: str) -> bool:
    hub_url = os.getenv("HUB_URL", "")
    hub_api_key = os.getenv("HUB_API_KEY", "")

    if not hub_url or not hub_api_key:
        logger.warn("HUB_URL or HUB_API_KEY not set - skipping hub registration")
        return False

    payload = {
        "answer": {
            "sessionID": session_id,
            "url": server_url
        },
        "apikey": hub_api_key,
        "task": task
    }

    verify_url = hub_url.rstrip("/") + "/verify"
    logger.info(f"Registering with hub: POST {verify_url}")
    logger.debug(f"Payload: {payload}")

    try:
        response = httpx.post(verify_url, json=payload, timeout=10)
        logger.info(f"Hub response: {response.status_code}")
        logger.debug(f"Hub response body: {response.text}")
        response.raise_for_status()
        logger.success(f"Hub registration OK: {response.json()}")
        return True
    except httpx.HTTPStatusError as e:
        logger.error(f"Hub registration failed: {e.response.status_code}")
        logger.error(f"Response body: {e.response.text}")
        return False
    except Exception as e:
        logger.error(f"Hub registration error: {e}")
        return False
