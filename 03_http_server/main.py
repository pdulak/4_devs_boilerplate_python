import sys
import os
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from typing import Any

_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.dirname(_here)
sys.path.insert(0, _root)
sys.path.insert(1, _here)

from dotenv import load_dotenv
load_dotenv(os.path.join(_root, ".env"))

from pydantic import ValidationError

from shared.logger import logger
from shared.llm_client import DEFAULT_MODEL
from session_store import get_or_create_session
from agent import run_agent
from hub import register_server
from models import ChatRequest, ChatResponse


def load_system_prompt() -> str:
    path = os.path.join(_here, "prompts", "system.txt")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


SYSTEM_PROMPT = load_system_prompt()
PORT = int(os.getenv("PORT", "3000"))



class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        logger.info(f"GET {self.path}")
        logger.debug(f"Request headers:\n{self.headers}")
        response_data = {"status": "OK"}
        logger.info(f"Response 200: {response_data}")
        self._send_json(200, response_data)

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body)
        except Exception:
            self._send_error(400, "Invalid JSON body")
            return

        logger.info(f"POST {self.path}")
        logger.debug(f"Request headers:\n{self.headers}")
        logger.info(f"Request body: {data}")

        try:
            request = ChatRequest(**data)
        except ValidationError as e:
            self._send_error(400, f"Invalid request: {e}")
            return

        if not request.sessionID:
            self._send_error(400, "sessionID is required")
            return

        if not request.msg:
            self._send_error(400, "msg is required")
            return

        logger.info(f"[{request.sessionID}] User: {request.msg}")

        messages = get_or_create_session(request.sessionID, SYSTEM_PROMPT)
        messages.append({"role": "user", "content": request.msg})

        reply = run_agent(messages, model=DEFAULT_MODEL)
        messages.append({"role": "assistant", "content": reply})

        logger.success(f"[{request.sessionID}] Assistant: {reply}")

        response = ChatResponse(msg=reply, sessionID=request.sessionID)
        response_data = response.model_dump()
        logger.info(f"Response 200: {response_data}")
        self._send_json(200, response_data)

    def _send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, status: int, message: str) -> None:
        logger.error(f"Response {status}: {message}")
        self._send_json(status, {"error": message})

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress default HTTP access log - we use our own logger
        pass


def main() -> None:
    server_url = os.getenv("SERVER_URL", f"http://localhost:{PORT}")

    logger.info(f"Starting HTTP server on port {PORT}")
    logger.info(f"Server URL: {server_url}")

    server = ThreadingHTTPServer(("127.0.0.1", PORT), ChatHandler)
    logger.success(f"Listening on http://127.0.0.1:{PORT}")

    hub_session_id = str(uuid.uuid4())
    logger.info(f"Hub session ID: {hub_session_id}")
    threading.Thread(
        target=register_server,
        args=(server_url,),
        kwargs={"session_id": hub_session_id, "task": "proxy"},
        daemon=True,
    ).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped")
        server.server_close()


if __name__ == "__main__":
    main()
