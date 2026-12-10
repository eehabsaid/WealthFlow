"""Local (PyTorch model server) provider: request/reply, optional key, settings screen API, connection test and factory."""

import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from ai.integrations.ai_provider import AVAILABLE_AI_PROVIDERS, LocalProvider, get_active_ai_provider
from ai.models import AISetting
from ai.services.credential_encryption import decrypt_credential
from ai.tests.support import make_sysadmin

User = get_user_model()
HTTP = "ai.integrations.local_provider.make_json_http_request"
REPLY = {"choices": [{"message": {"content": " Hi ", "tool_calls": [{"id": "c1"}]}, "finish_reason": "tool_calls"}],
         "usage": {"prompt_tokens": 5, "completion_tokens": 2}}


class LocalProviderTests(TestCase):
    def setUp(self):
        AISetting.objects.all().delete()

    @patch(HTTP)
    def test_generate_reads_content_tools_and_usage(self, http):
        http.return_value = (REPLY, 200, None)
        out = LocalProvider(model="m", base_url="http://x:8000/v1/").generate([{"role": "user", "content": "q"}], tools=[{"type": "function"}])
        self.assertEqual((out["content"], out["tool_calls"], out["prompt_tokens"], out["completion_tokens"], out["error"]), ("Hi", [{"id": "c1"}], 5, 2, None))
        sent = http.call_args.kwargs
        self.assertEqual(sent["url"], "http://x:8000/v1/chat/completions")
        self.assertEqual(sent["payload"]["model"], "m")
        self.assertFalse(sent["payload"]["stream"])
        self.assertEqual(sent["payload"]["tools"], [{"type": "function"}])

    @patch(HTTP)
    def test_no_key_means_no_authorization_header_and_a_key_is_sent_when_set(self, http):
        http.return_value = (REPLY, 200, None)
        LocalProvider(model="m").generate([{"role": "user", "content": "q"}])
        self.assertEqual(http.call_args.kwargs["headers"], {})
        LocalProvider(model="m", api_key="k1").generate([{"role": "user", "content": "q"}])
        self.assertEqual(http.call_args.kwargs["headers"], {"Authorization": "Bearer k1"})

    @patch(HTTP)
    def test_temperature_zero_is_sent_and_user_limits_are_used(self, http):
        http.return_value = (REPLY, 200, None)
        provider = LocalProvider(model="m")
        provider.user_options = {"max_tokens": "512", "top_p": "0.8", "temperature": "0.3"}
        provider.generate([{"role": "user", "content": "q"}], temperature=0)
        payload = http.call_args.kwargs["payload"]
        self.assertEqual((payload["temperature"], payload["max_tokens"], payload["top_p"]), (0.0, 512, 0.8))

    def test_missing_model_is_an_error_without_a_network_call(self):
        with patch(HTTP) as http:
            out = LocalProvider(model="").generate([{"role": "user", "content": "q"}])
        self.assertIn("unconfigured", out["error"])
        http.assert_not_called()

    @patch(HTTP)
    def test_server_error_is_returned_with_the_key_hidden(self, http):
        http.return_value = (None, 401, "HTTP 401 for key sekret-key")
        out = LocalProvider(model="m", api_key="sekret-key").generate([{"role": "user", "content": "q"}])
        self.assertNotIn("sekret-key", out["error"])
        self.assertEqual(out["content"], "")

    @patch(HTTP)
    def test_bad_reply_shape_is_an_error_not_a_crash(self, http):
        http.return_value = (["x"], 200, None)
        self.assertIn("Invalid response", LocalProvider(model="m").generate([{"role": "user", "content": "q"}])["error"])

    @patch(HTTP)
    def test_list_models_check_connection_and_availability(self, http):
        http.return_value = ({"data": [{"id": "wealthflow-local"}, {"id": ""}]}, 200, None)
        provider = LocalProvider(model="wealthflow-local")
        self.assertEqual(provider.list_models(), [{"name": "wealthflow-local", "model": "wealthflow-local"}])
        self.assertTrue(provider.check_connection()["reachable"])
        self.assertTrue(provider.check_model_available("WealthFlow-Local"))
        self.assertFalse(provider.check_model_available("other"))
        http.return_value = (None, None, "connection refused")
        self.assertFalse(provider.check_connection()["reachable"])
        self.assertEqual(provider.list_models(), [])

    def test_from_settings_decrypts_the_key_and_reads_url_and_model(self):
        from ai.services.credential_encryption import encrypt_credential

        AISetting.set("ai_local_api_key", encrypt_credential("k2"))
        AISetting.set("ai_local_model", "m2")
        AISetting.set("ai_local_url", "http://host:9/v1")
        provider = LocalProvider.from_settings()
        self.assertEqual((provider.api_key, provider.model, provider.base_url), ("k2", "m2", "http://host:9/v1"))

    def test_factory_returns_the_local_provider_when_selected(self):
        AISetting.set("ai_enabled", "true")
        AISetting.set("ai_provider", "local")
        AISetting.set("ai_local_model", "m")
        self.assertIsInstance(get_active_ai_provider(), LocalProvider)
        AISetting.set("ai_provider", "ollama")
        self.assertNotIsInstance(get_active_ai_provider(), LocalProvider)

    def test_schema_is_listed_with_optional_key_and_no_required_fields(self):
        schema = AVAILABLE_AI_PROVIDERS["local"].get_config_schema()
        self.assertEqual([f["name"] for f in schema["fields"]], ["ai_local_url", "ai_local_model", "ai_local_api_key"])
        self.assertFalse(any(f["required"] for f in schema["fields"]))
        self.assertTrue(next(f for f in schema["fields"] if f["name"] == "ai_local_api_key")["is_secret"])


class LocalProviderSettingsApiTests(TestCase):
    def setUp(self):
        AISetting.objects.all().delete()
        self.admin = User.objects.create_superuser(username="admin", password="password")
        make_sysadmin(self.admin)
        self.client.force_login(self.admin)

    def post(self, path, data):
        return self.client.post(path, data=json.dumps(data), content_type="application/json")

    def test_save_then_get_round_trip_masks_the_key(self):
        resp = self.post("/api/settings/ai/", {"ai_enabled": True, "ai_provider": "local", "ai_local_model": "wf", "ai_local_url": "http://127.0.0.1:8000/v1", "ai_local_api_key": "abcd1234"})
        self.assertEqual(resp.status_code, 200)
        stored = AISetting.get("ai_local_api_key", "", user=self.admin)
        self.assertTrue(stored.startswith("enc:"))
        self.assertEqual(decrypt_credential(stored), "abcd1234")
        data = self.client.get("/api/settings/ai/").json()
        self.assertEqual((data["ai_provider"], data["ai_local_model"], data["ai_local_url"], data["ai_local_is_configured"]), ("local", "wf", "http://127.0.0.1:8000/v1", True))
        self.assertEqual(data["ai_local_api_key"], "••••1234")
        self.assertNotIn("abcd1234", json.dumps(data))

    def test_masked_key_resubmission_keeps_the_stored_key(self):
        self.post("/api/settings/ai/", {"ai_provider": "local", "ai_local_api_key": "abcd1234"})
        before = AISetting.get("ai_local_api_key", "", user=self.admin)
        self.post("/api/settings/ai/", {"ai_provider": "local", "ai_local_api_key": "••••1234", "ai_local_model": "wf"})
        self.assertEqual(AISetting.get("ai_local_api_key", "", user=self.admin), before)

    def test_switching_provider_back_and_forth_keeps_each_providers_settings(self):
        self.post("/api/settings/ai/", {"ai_provider": "local", "ai_local_model": "wf"})
        self.post("/api/settings/ai/", {"ai_provider": "ollama", "ai_model": "qwen3:8b"})
        data = self.client.get("/api/settings/ai/").json()
        self.assertEqual((data["ai_provider"], data["ai_local_model"]), ("ollama", "wf"))
        self.post("/api/settings/ai/", {"ai_provider": "local"})
        self.assertEqual(self.client.get("/api/settings/ai/").json()["ai_provider"], "local")

    def test_provider_list_includes_local(self):
        keys = [p["key"] for p in self.client.get("/api/settings/ai/providers/").json()["providers"]]
        self.assertIn("local", keys)

    @patch(HTTP)
    def test_connection_test_uses_the_form_values(self, http):
        http.return_value = ({"data": [{"id": "wf"}]}, 200, None)
        resp = self.post("/api/settings/ai/test-connection/", {"provider": "local", "base_url": "http://127.0.0.1:8123/v1", "model": "wf"})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["reachable"])
        self.assertTrue(all(call.kwargs["url"].startswith("http://127.0.0.1:8123/v1") for call in http.call_args_list))

    @patch(HTTP)
    def test_connection_test_reports_a_stopped_server(self, http):
        http.return_value = (None, None, "URL Error: [Errno 111] Connection refused")
        resp = self.post("/api/settings/ai/test-connection/", {"provider": "local", "base_url": "http://127.0.0.1:1/v1", "model": "wf"})
        self.assertEqual(resp.status_code, 400)
        self.assertFalse(resp.json()["reachable"])
        self.assertIn("refused", resp.json()["error"])
