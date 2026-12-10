"""Both halves together: the real LocalProvider and the coding agent's Local adapter talk to the real HTTP server (a fake model behind it)."""

import threading
from http.server import ThreadingHTTPServer

from django.test import SimpleTestCase

from ai.dev_agent.providers.adapters import Local
from ai.integrations.ai_provider import LocalProvider
from ai.local_server.api import make_handler
from ai.local_server.tests.fake_model import FakeHolder

CALL = '<tool_call>{"name": "get_balance", "arguments": {"month": "2026-12"}}</tool_call>'
USER = [{"role": "user", "content": "x"}]


class LocalRoundTripTests(SimpleTestCase):
    def serve(self, reply, **cfg):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(FakeHolder(reply, **cfg)))
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (httpd.shutdown(), httpd.server_close()))
        return f"http://127.0.0.1:{httpd.server_port}/v1"

    def test_wealthflow_provider_gets_answer_and_models(self):
        provider = LocalProvider(model="wealthflow-local", base_url=self.serve("Four."))
        self.assertEqual(provider.generate([{"role": "user", "content": "2+2"}])["content"], "Four.")
        self.assertTrue(provider.check_connection()["reachable"])
        self.assertTrue(provider.check_model_available("wealthflow-local"))

    def test_wealthflow_provider_gets_tool_calls(self):
        provider = LocalProvider(model="wealthflow-local", base_url=self.serve(CALL))
        out = provider.generate(USER, tools=[{"type": "function", "function": {"name": "get_balance"}}])
        self.assertEqual(out["tool_calls"][0]["function"]["name"], "get_balance")
        self.assertEqual(out["done_reason"], "tool_calls")

    def test_key_is_enforced_end_to_end(self):
        url = self.serve("ok", api_key="secret")
        self.assertTrue(LocalProvider(model="m", base_url=url, api_key="wrong").generate(USER)["error"])
        self.assertEqual(LocalProvider(model="m", base_url=url, api_key="secret").generate(USER)["content"], "ok")

    def test_server_error_reaches_the_provider_as_an_error(self):
        out = LocalProvider(model="m", base_url=self.serve("x", max_context=3)).generate([{"role": "user", "content": "far too long for the limit"}])
        self.assertEqual(out["content"], "")
        self.assertTrue(out["error"])

    def test_coding_agent_adapter_gets_native_tool_calls(self):
        tools = [{"name": "get_balance", "description": "d", "parameters": {"type": "object", "properties": {}}}]
        reply = Local("wealthflow-local", self.serve(CALL), "").complete("sys", USER, tools=tools)
        self.assertEqual(reply.tool_calls[0]["name"], "get_balance")
        self.assertEqual(reply.tool_calls[0]["args"], {"month": "2026-12"})
