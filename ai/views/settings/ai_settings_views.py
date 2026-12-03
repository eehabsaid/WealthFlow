# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false

"""NOTE: part of the settings/ai/ domain package. If this file
grows past ~200 lines, split it further within this folder and update
core/views/settings/__init__.py accordingly."""

import json
from django.http import JsonResponse
from django.views import View

from ai.utils.json_body import parse_json_body
from ai.views.mixins import AdminRequiredMixin
from ai.views.settings.ai_pipeline_settings import (
    persist_pipeline_settings,
    validate_pipeline_settings,
)
from ai.views.settings.ai_settings_get_helpers import build_ai_settings_get_payload
from ai.views.settings.ai_image_settings_helpers import persist_image_settings, validate_image_settings_data
from ai.views.settings.ai_speech_settings_helpers import (
    validate_speech_settings_data, persist_speech_settings,
)
from ai.views.settings.ai_settings_save_helpers import (
    validate_ai_settings_post_data,
    persist_ai_settings,
    run_ai_settings_connection_test,
)
from ai.views.settings.bedrock_settings import validate_bedrock_settings

# ══════════════════════════════════════════════════════════════
# AI ADVISOR SETTINGS VIEW — single app-wide configuration
# (owner=NULL rows only; sysadmin-only, see SYSADMIN_ONLY_SETTINGS_TABS)
# ══════════════════════════════════════════════════════════════


class AISettingsView(AdminRequiredMixin, View):
    def get(self, request):
        return JsonResponse(build_ai_settings_get_payload(user=None))

    def post(self, request):
        try:
            data = parse_json_body(request)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

        validated, error_response = validate_ai_settings_post_data(data)
        if error_response:
            return error_response
        bedrock_error = validate_bedrock_settings(
            data, provider=validated["provider"], enabled=validated["enabled"]
        )
        if bedrock_error:
            return JsonResponse({"error": bedrock_error}, status=400)

        speech_error = validate_speech_settings_data(data)
        if speech_error:
            return JsonResponse({"error": speech_error}, status=400)

        image_error = validate_image_settings_data(data)
        if image_error:
            return JsonResponse({"error": image_error}, status=400)

        pipeline_validated, pipeline_error = validate_pipeline_settings(data)
        if pipeline_error:
            return pipeline_error

        persist_ai_settings(data, validated, user=None)
        persist_pipeline_settings(pipeline_validated, user=None)
        persist_speech_settings(data)
        persist_image_settings(data)
        connection_ok, test_error = run_ai_settings_connection_test(
            validated["enabled"], validated["model"], user=None
        )
        message_key = "ai_save_success" if (not validated["enabled"] or connection_ok) else "ai_save_success_test_failed"

        return JsonResponse({
            "ok": True,
            "connection_ok": connection_ok,
            "message_key": message_key,
            "test_error": test_error,
        })
