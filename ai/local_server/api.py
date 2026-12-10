"""The HTTP side: /health, /v1/models, /v1/chat/completions (OpenAI-compatible, standard library only)."""

from __future__ import annotations

import hmac
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ai.local_server.generate import RequestError, complete
from ai.local_server.holder import ModelHolder

logger = logging.getLogger(__name__)
MAX_BODY = 32 * 1024 * 1024


def make_handler(holder: ModelHolder):
    cfg = holder.cfg

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            logger.info("%s %s", self.address_string(), fmt % args)

        def _send(self, status: int, payload: dict) -> None:
            raw = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _authorized(self) -> bool:
            if not cfg.api_key:
                return True
            sent = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            return hmac.compare_digest(sent, cfg.api_key)

        def do_GET(self):
            if self.path == "/health":
                return self._send(200, {"status": "ok", "model": cfg.served_name, "loaded": holder.loaded})
            if not self._authorized():
                return self._send(401, {"error": {"message": "invalid API key"}})
            if self.path in ("/v1/models", "/models"):
                return self._send(200, {"object": "list", "data": [{"id": cfg.served_name, "object": "model", "owned_by": "local"}]})
            self._send(404, {"error": {"message": "not found"}})

        def do_POST(self):
            if not self._authorized():
                return self._send(401, {"error": {"message": "invalid API key"}})
            if self.path not in ("/v1/chat/completions", "/chat/completions"):
                return self._send(404, {"error": {"message": "not found"}})
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                return self._send(400, {"error": {"message": "missing or too large request body"}})
            try:
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError
            except ValueError:
                return self._send(400, {"error": {"message": "request body is not a JSON object"}})
            if body.get("stream"):
                return self._send(400, {"error": {"message": "streaming is not supported, send stream=false"}})
            try:
                self._send(200, complete(holder, body))
            except RequestError as exc:
                self._send(400, {"error": {"message": str(exc)}})
            except Exception as exc:   # a failed generation must reach the client as an error, never kill the server
                logger.exception("generation failed")
                self._send(500, {"error": {"message": f"generation failed: {type(exc).__name__}: {exc}"}})

    return Handler


def _idle_watcher(holder: ModelHolder, stop: threading.Event) -> None:
    while not stop.wait(30):
        holder.unload_if_idle()


def serve(holder: ModelHolder) -> None:
    server = ThreadingHTTPServer((holder.cfg.host, holder.cfg.port), make_handler(holder))
    stop = threading.Event()
    threading.Thread(target=_idle_watcher, args=(holder, stop), daemon=True).start()
    try:
        server.serve_forever()
    finally:
        stop.set()
        server.server_close()
