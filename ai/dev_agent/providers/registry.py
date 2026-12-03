"""Pick the configured provider and model; the user chooses both in agent_settings.json. Credentials come from the SecretStore only."""

from __future__ import annotations

from ai.dev_agent.providers.adapters import Anthropic, Gemini, Ollama, OpenAI
from ai.dev_agent.providers.bedrock import Bedrock
from ai.dev_agent.providers.base import Provider, ProviderError

PROVIDERS = {"ollama": Ollama, "anthropic": Anthropic, "openai": OpenAI, "gemini": Gemini, "bedrock": Bedrock}
KEY_OPTIONAL = {"ollama"}


def build_provider(settings: dict, secrets) -> Provider:
    name = settings["provider"]
    if name not in PROVIDERS:
        raise ProviderError(f"unknown provider '{name}'")
    if not settings.get("model"):
        raise ProviderError("no model chosen: run `python -m ai.dev_agent settings set model <name>`")
    key = secrets.get(name) or ""
    if not key and name not in KEY_OPTIONAL:
        raise ProviderError(f"no API key stored for {name}: run `python -m ai.dev_agent set-key {name}`")
    config = settings["providers"][name]
    if name == "bedrock":
        from ai.integrations.bedrock_provider.validation import json_object

        return Bedrock(
            settings["model"],
            config["base_url"],
            key,
            settings["timeout_s"],
            settings["max_output_tokens"],
            settings["context_window"],
            region=config.get("region", ""),
            inference_config=json_object(config.get("inference_config", ""), "Inference configuration"),
            additional_model_request_fields=json_object(
                config.get("additional_model_request_fields", ""),
                "Additional model request fields",
            ),
            supports_tools=config.get("supports_tools", False),
        )
    return PROVIDERS[name](settings["model"], config["base_url"], key, settings["timeout_s"],
                           settings["max_output_tokens"], settings["context_window"])
