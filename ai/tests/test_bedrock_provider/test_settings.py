import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from ai.integrations.ai_provider import BedrockProvider, get_active_ai_provider
from ai.models import AISetting
from ai.services.credential_encryption import decrypt_credential, encrypt_credential
from ai.tests.support import make_sysadmin


class BedrockSettingsTests(TestCase):
    def setUp(self):
        AISetting.objects.all().delete()
        user_model = get_user_model()
        self.admin = user_model.objects.create_superuser(
            username="bedrock-admin", password="pw"
        )
        make_sysadmin(self.admin)
        self.client.force_login(self.admin)

    def test_global_settings_encrypt_and_mask_key_without_changing_other_provider(self):
        AISetting.set("ai_openai_model", "kept-openai")
        payload = {
            "ai_enabled": False,
            "ai_provider": "bedrock",
            "ai_model": "vendor.model-v1",
            "ai_bedrock_model": "vendor.model-v1",
            "ai_bedrock_api_key": "bedrock-global-secret",
            "ai_bedrock_region": "us-east-1",
            "ai_bedrock_endpoint": "",
            "ai_bedrock_inference_config": '{"topP": 0.8}',
            "ai_bedrock_additional_model_request_fields": '{"top_k": 22}',
            "ai_bedrock_supports_tools": False,
        }
        response = self.client.post(
            "/api/settings/ai/", json.dumps(payload), content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        stored = AISetting.get("ai_bedrock_api_key")
        self.assertTrue(stored.startswith("enc:"))
        self.assertEqual(decrypt_credential(stored), "bedrock-global-secret")
        self.assertEqual(AISetting.get("ai_openai_model"), "kept-openai")
        shown = self.client.get("/api/settings/ai/").json()
        self.assertNotIn("bedrock-global-secret", json.dumps(shown))
        self.assertTrue(shown["ai_bedrock_api_key"].startswith("••••"))

    def test_invalid_bedrock_region_rejected_before_settings_are_saved(self):
        response = self.client.post(
            "/api/settings/ai/",
            json.dumps(
                {
                    "ai_provider": "bedrock",
                    "ai_enabled": False,
                    "ai_bedrock_region": "bad",
                    "ai_bedrock_endpoint": "",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AISetting.get("ai_provider", "ollama"), "ollama")

    def test_connection_test_reports_invalid_bedrock_json_as_client_error(self):
        response = self.client.post(
            "/api/settings/ai/test-connection/",
            json.dumps(
                {
                    "provider": "bedrock",
                    "ai_bedrock_region": "us-east-1",
                    "ai_bedrock_inference_config": "not-json",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("valid JSON", response.json()["error"])

    def test_user_bedrock_credentials_and_model_are_independent(self):
        AISetting.set("ai_bedrock_api_key", encrypt_credential("shared-bedrock-secret"))
        payload = {
            "use_general": False,
            "ai_enabled": True,
            "ai_provider": "bedrock",
            "ai_model": "vendor.user-model",
            "ai_bedrock_model": "vendor.user-model",
            "ai_bedrock_api_key": "user-bedrock-secret",
            "ai_bedrock_region": "eu-west-1",
            "ai_bedrock_endpoint": "",
            "ai_bedrock_inference_config": '{"temperature": 0.1}',
            "ai_bedrock_additional_model_request_fields": "",
            "ai_bedrock_supports_tools": False,
        }
        with patch(
            "ai.views.settings.ai_user_settings_views.run_ai_settings_connection_test",
            return_value=(True, None),
        ):
            response = self.client.post(
                "/api/settings/ai/me/",
                json.dumps(payload),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 200)
        stored_user_key = AISetting.get("ai_bedrock_api_key", user=self.admin)
        self.assertTrue(stored_user_key.startswith("enc:"))
        self.assertEqual(decrypt_credential(stored_user_key), "user-bedrock-secret")
        self.assertEqual(
            decrypt_credential(AISetting.get("ai_bedrock_api_key")),
            "shared-bedrock-secret",
        )
        shown = self.client.get("/api/settings/ai/me/").json()
        self.assertNotIn("user-bedrock-secret", json.dumps(shown))
        self.assertTrue(shown["fields"]["ai_bedrock_api_key"].startswith("••••"))
        provider = get_active_ai_provider(user=self.admin)
        self.assertIsInstance(provider, BedrockProvider)
        self.assertEqual(
            (provider.model, provider.region, provider.api_key),
            ("vendor.user-model", "eu-west-1", "user-bedrock-secret"),
        )
