import json
from unittest.mock import patch

from django.test import TestCase

from ai.integrations.ai_provider import (
    AVAILABLE_AI_PROVIDERS,
    BedrockProvider,
    get_active_ai_provider,
)
from ai.integrations.bedrock_provider.validation import validate_bedrock_endpoint
from ai.models import AISetting
from ai.services.credential_encryption import encrypt_credential


class BedrockProviderTests(TestCase):
    def setUp(self):
        AISetting.objects.all().delete()

    def test_registered_configurable_provider_and_region_endpoint_validation(self):
        self.assertIs(AVAILABLE_AI_PROVIDERS["bedrock"], BedrockProvider)
        schema = BedrockProvider.get_config_schema()
        self.assertEqual(schema["key"], "bedrock")
        self.assertTrue(
            any(
                field["name"] == "ai_bedrock_supports_tools"
                for field in schema["fields"]
            )
        )
        self.assertEqual(
            validate_bedrock_endpoint("us-east-1", ""),
            "https://bedrock-runtime.us-east-1.amazonaws.com",
        )
        with self.assertRaisesRegex(ValueError, "valid AWS region"):
            validate_bedrock_endpoint("not-a-region", "")
        with self.assertRaisesRegex(ValueError, "must match"):
            validate_bedrock_endpoint(
                "us-east-1", "https://bedrock-runtime.eu-west-1.amazonaws.com"
            )
        with self.assertRaisesRegex(ValueError, "HTTPS URL"):
            validate_bedrock_endpoint("us-east-1", "http://example.test")

    @patch("ai.integrations.bedrock_provider.provider.make_json_http_request")
    def test_converse_payload_maps_messages_usage_and_opt_in_tools(self, request):
        request.return_value = (
            {
                "output": {"message": {"content": [{"text": "done"}]}},
                "usage": {"inputTokens": 12, "outputTokens": 4},
                "stopReason": "end_turn",
            },
            200,
            None,
        )
        provider = BedrockProvider(
            api_key="bedrock-secret",
            model="vendor.model-v1",
            region="us-east-1",
            inference_config={"temperature": 0.3},
            additional_model_request_fields={"top_k": 30},
        )
        messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "hello"},
        ]
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "read",
                    "parameters": {"type": "object"},
                },
            }
        ]

        no_tools = provider.generate(messages, tools=tools)
        sent = request.call_args.kwargs
        self.assertNotIn("toolConfig", sent["payload"])
        self.assertEqual(sent["headers"]["Authorization"], "Bearer bedrock-secret")
        self.assertEqual(
            sent["payload"]["inferenceConfig"], {"maxTokens": 2048, "temperature": 0.3}
        )
        self.assertEqual(sent["payload"]["additionalModelRequestFields"], {"top_k": 30})
        self.assertEqual(no_tools["prompt_tokens"], 12)

        request.return_value = (
            {
                "output": {
                    "message": {
                        "content": [
                            {"text": "done"},
                            {
                                "toolUse": {
                                    "toolUseId": "t1",
                                    "name": "read_file",
                                    "input": {"path": "a.py"},
                                }
                            },
                        ]
                    }
                },
                "usage": {"inputTokens": 12, "outputTokens": 4},
                "stopReason": "tool_use",
            },
            200,
            None,
        )
        unsolicited = provider.generate(messages, tools=tools)
        self.assertIn("native tool support is disabled", unsolicited["error"])
        self.assertIsNone(unsolicited["tool_calls"])
        provider.supports_tools = True
        with_tools = provider.generate(messages, tools=tools)
        self.assertEqual(
            request.call_args.kwargs["payload"]["toolConfig"]["tools"][0]["toolSpec"][
                "name"
            ],
            "read_file",
        )
        self.assertEqual(
            with_tools["tool_calls"][0]["function"]["arguments"],
            json.dumps({"path": "a.py"}),
        )
        self.assertEqual(
            (with_tools["content"], with_tools["completion_tokens"]), ("done", 4)
        )

    @patch("ai.integrations.bedrock_provider.provider.make_json_http_request")
    def test_image_blocks_are_encoded_and_unsupported_types_fail_explicitly(
        self, request
    ):
        request.return_value = (
            {"output": {"message": {"content": [{"text": "read"}]}}},
            200,
            None,
        )
        provider = BedrockProvider(api_key="secret", model="model", region="us-east-1")
        result = provider.generate(
            [
                {
                    "role": "user",
                    "content": "Describe this.",
                    "images": [{"mime": "image/jpg", "data": "YWJj"}],
                }
            ]
        )
        blocks = request.call_args.kwargs["payload"]["messages"][0]["content"]
        self.assertEqual(
            blocks[1], {"image": {"format": "jpeg", "source": {"bytes": "YWJj"}}}
        )
        self.assertIsNone(result["error"])

        request.reset_mock()
        invalid = provider.generate(
            [
                {
                    "role": "user",
                    "content": "Describe this.",
                    "images": [{"mime": "image/svg+xml", "data": "PHN2Zy8+"}],
                }
            ]
        )
        self.assertIn("does not support image type", invalid["error"])
        request.assert_not_called()

    def test_configured_provider_uses_encrypted_key_and_global_model_settings(self):
        AISetting.set("ai_enabled", "true")
        AISetting.set("ai_provider", "bedrock")
        AISetting.set("ai_bedrock_api_key", encrypt_credential("settings-secret"))
        AISetting.set("ai_bedrock_model", "vendor.model-v1")
        AISetting.set("ai_bedrock_region", "us-east-1")
        provider = get_active_ai_provider()
        self.assertIsInstance(provider, BedrockProvider)
        self.assertEqual(
            (provider.model, provider.region, provider.api_key),
            ("vendor.model-v1", "us-east-1", "settings-secret"),
        )
