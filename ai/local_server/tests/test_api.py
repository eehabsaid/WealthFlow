"""The real HTTP server on a free port with a fake model: health, models list, chat, key check, error answers."""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from ai.local_server.api import make_handler
from ai.local_server.tests.fake_model import FakeHolder


@pytest.fixture
def server():
    started = []

    def start(**cfg):
        holder = FakeHolder("Four.", **cfg)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(holder))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        started.append(httpd)
        return f"http://127.0.0.1:{httpd.server_port}"
    yield start
    for httpd in started:
        httpd.shutdown()
        httpd.server_close()


def call(url, body=None, key=None, raw=None):
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def test_health_and_models(server):
    base = server()
    assert call(base + "/health") == (200, {"status": "ok", "model": "wealthflow-local", "loaded": True})
    status, data = call(base + "/v1/models")
    assert status == 200 and data["data"][0]["id"] == "wealthflow-local"


def test_chat_completion(server):
    status, data = call(server() + "/v1/chat/completions", {"messages": [{"role": "user", "content": "2+2"}]})
    assert status == 200 and data["choices"][0]["message"]["content"] == "Four."


def test_api_key_is_enforced_but_health_stays_open(server):
    base = server(api_key="secret")
    assert call(base + "/health")[0] == 200
    assert call(base + "/v1/models")[0] == 401
    assert call(base + "/v1/models", key="wrong")[0] == 401
    assert call(base + "/v1/models", key="secret")[0] == 200
    assert call(base + "/v1/chat/completions", {"messages": [{"role": "user", "content": "x"}]})[0] == 401


@pytest.mark.parametrize("body,raw,word", [(None, b"not json", "JSON"), ({"messages": []}, None, "messages"), ({"messages": [{"role": "user", "content": "x"}], "stream": True}, None, "streaming")])
def test_bad_requests_get_a_clear_400(server, body, raw, word):
    status, data = call(server() + "/v1/chat/completions", body, raw=raw)
    assert status == 400 and word in data["error"]["message"]


def test_unknown_path_is_404(server):
    assert call(server() + "/nope")[0] == 404
    assert call(server() + "/nope", {"a": 1})[0] == 404
