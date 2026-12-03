"""Verify the global AI Advisor exposes model-configurable Bedrock controls."""

from pathlib import Path

from tests.modules.settings.common import open_ai_section

SETTINGS_URL = "/api/settings/ai/"


def test_ai_bedrock_settings(context, reporter, screenshot_logger):
    page = context.page
    context.goto_route("#settings-aiadvisor")
    open_ai_section(page, "provider")
    page.wait_for_selector("#aiProviderSelect", timeout=20000)

    original_provider = page.input_value("#aiProviderSelect")
    page.select_option("#aiProviderSelect", "bedrock")
    page.wait_for_selector("#ai_bedrock_region", timeout=10000)
    controls = (
        "#ai_bedrock_api_key",
        "#ai_bedrock_region",
        "#ai_bedrock_endpoint",
        "#ai_bedrock_inference_config",
        "#ai_bedrock_additional_model_request_fields",
        "#ai_bedrock_supports_tools",
    )
    shown = all(page.locator(selector).count() == 1 for selector in controls)
    page.fill("#aiModelInput", "user-selected-model-id")
    model_editable = page.input_value("#aiModelInput") == "user-selected-model-id"
    shot = screenshot_logger.capture(
        page,
        "settings",
        "ai_bedrock_provider",
        "none",
        "view",
        "ok" if shown and model_editable else "fail",
    )
    if shown and model_editable:
        docs_shot = (
            Path(__file__).resolve().parents[3]
            / "docs"
            / "screenshots"
            / "latest"
            / "settings_ai_advisor.png"
        )
        page.screenshot(path=str(docs_shot), full_page=True)
    reporter.add_step(
        "AI Advisor exposes configurable Bedrock model and capability fields",
        "Settings",
        "PASS" if shown and model_editable else "FAIL",
        f"provider={page.input_value('#aiProviderSelect')}, controls={shown}, model remains user-entered",
        screenshot_path=shot,
    )
    if original_provider != "bedrock":
        page.select_option("#aiProviderSelect", original_provider)

    context.goto_route("#settings-myai")
    reporter.pages_visited.add("Settings -> My AI Settings")
    page.wait_for_selector("#myAIUseGeneral", timeout=20000)
    if page.is_checked("#myAIUseGeneral"):
        page.click("#myAIUseGeneral")
    page.select_option("#ai_provider", "bedrock")
    own_controls = (
        "#ai_bedrock_model",
        "#ai_bedrock_api_key",
        "#ai_bedrock_region",
        "#ai_bedrock_endpoint",
        "#ai_bedrock_inference_config",
        "#ai_bedrock_additional_model_request_fields",
        "#ai_bedrock_supports_tools",
    )
    own_shown = all(page.locator(selector).count() == 1 for selector in own_controls)
    own_shot = screenshot_logger.capture(
        page,
        "settings",
        "my_ai_bedrock_provider",
        "none",
        "view",
        "ok" if own_shown else "fail",
    )
    if own_shown:
        docs_shot = (
            Path(__file__).resolve().parents[3]
            / "docs"
            / "screenshots"
            / "latest"
            / "settings_my_ai_settings.png"
        )
        page.screenshot(path=str(docs_shot), full_page=True)
    reporter.add_step(
        "My AI Settings exposes independent Bedrock configuration fields",
        "Settings",
        "PASS" if own_shown else "FAIL",
        f"provider={page.input_value('#ai_provider')}, controls={own_shown}",
        screenshot_path=own_shot,
    )
