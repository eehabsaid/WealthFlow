# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false

"""NOTE: single-resource file. If it grows past ~200 lines, split it and
move the resulting files into a settings/<domain>/ subfolder (see
settings/ai/ or settings/gold/ for the pattern: an empty __init__.py plus
one file per concern), then update core/views/settings/__init__.py.

Some keys here are per-user (see USER_SCOPED_SETTING_KEYS), some are
platform-global (everything else — SMTP, available_languages, etc.).
active_language is a further special case, backed by
UserProfile.preferred_language rather than a per-user AppSettings row."""


import json
from django.http import JsonResponse
from django.views import View
from django.db import transaction

from core.validators.json_body import parse_json_body
from core.models import AppSettings
from core.constants.user_scoped_settings import (
    ACTIVE_LANGUAGE_KEY,
    ACTIVE_THEME_KEY,
    INTEGER_SETTING_RANGES,
    USER_SCOPED_SETTING_KEYS,
)
from core.services.themes import is_known_theme, user_theme
from core.views.settings.settings_access import SettingsAccess


def _resolve_for_user(request):
    """Global rows, overlaid with the current user's own rows for
    user-scoped keys, overlaid with their preferred_language for the
    active_language special case."""
    user = request.user if request.user.is_authenticated else None
    qs = AppSettings.objects.filter(owner=None)
    resolved = {s.key: s.value for s in qs}
    if user is not None:
        own = AppSettings.objects.filter(owner=user, key__in=USER_SCOPED_SETTING_KEYS)
        resolved.update({s.key: s.value for s in own})
        from core.authentication.services import AuthWorkflowService

        profile = AuthWorkflowService.get_profile(user)
        if profile.preferred_language:
            resolved[ACTIVE_LANGUAGE_KEY] = profile.preferred_language
        resolved[ACTIVE_THEME_KEY] = user_theme(user)["id"]
    return resolved


def _out_of_range_key(items):
    """Return the first key whose value is not an integer inside its allowed range."""
    for key, val in items:
        bounds = INTEGER_SETTING_RANGES.get(key)
        if bounds is None:
            continue
        try:
            number = int(str(val).strip())
        except ValueError:
            return key
        if not bounds[0] <= number <= bounds[1]:
            return key
    return None


class SettingsView(View):
    def get(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required"}, status=401)
        access = SettingsAccess(request.user)
        return JsonResponse({"settings": access.filter_for_read(_resolve_for_user(request))})

    def post(self, request):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required"}, status=401)
        data = parse_json_body(request, allow_list=True)
        items = []

        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and "key" in item and "value" in item:
                    items.append((str(item["key"]), item["value"]))
        elif isinstance(data, dict):
            if "settings" in data:
                raw_settings = data["settings"]
                if isinstance(raw_settings, dict):
                    for k, v in raw_settings.items():
                        items.append((str(k), v))
                elif isinstance(raw_settings, list):
                    for item in raw_settings:
                        if isinstance(item, dict) and "key" in item and "value" in item:
                            items.append((str(item["key"]), item["value"]))
            elif "key" in data and "value" in data:
                items.append((str(data["key"]), data["value"]))
            else:
                for k, v in data.items():
                    items.append((str(k), v))

        if not items:
            return JsonResponse({"error": "No settings provided"}, status=400)

        access = SettingsAccess(request.user)
        if not all(access.can_write(key) for key, _ in items):
            return JsonResponse({"error": "Permission denied"}, status=403)
        invalid_key = _out_of_range_key(items)
        if invalid_key:
            return JsonResponse({"error": f"invalid value for {invalid_key}"}, status=400)

        if any(key == ACTIVE_THEME_KEY and not is_known_theme(val) for key, val in items):
            return JsonResponse({"error": f"invalid value for {ACTIVE_THEME_KEY}"}, status=400)

        user = request.user
        saved = {}
        with transaction.atomic():
            for key, val in items:
                val_str = (
                    val
                    if isinstance(val, str)
                    else json.dumps(val)
                    if isinstance(val, (dict, list))
                    else str(val)
                    if val is not None
                    else ""
                )
                if key == ACTIVE_LANGUAGE_KEY and user is not None:
                    from core.authentication.services import AuthWorkflowService

                    profile = AuthWorkflowService.get_profile(user)
                    profile.preferred_language = val_str
                    profile.save(update_fields=["preferred_language"])
                    saved[key] = val_str
                    continue
                if key == ACTIVE_THEME_KEY and user is not None:
                    from core.authentication.services import AuthWorkflowService

                    profile = AuthWorkflowService.get_profile(user)
                    profile.preferred_theme = val_str
                    profile.save(update_fields=["preferred_theme"])
                    saved[key] = val_str
                    continue
                scoped_user = user if (user is not None and key in USER_SCOPED_SETTING_KEYS) else None
                obj = AppSettings.set(key, val_str, user=scoped_user)
                saved[obj.key] = obj.value

        if isinstance(data, dict) and "key" in data and "value" in data and len(items) == 1 and "settings" not in data:
            return JsonResponse({"key": items[0][0], "value": saved.get(items[0][0], "")})

        return JsonResponse({"status": "ok", "settings": saved})

    def delete(self, request):
        """Reset one per-user setting: removes the caller's own row so the key is unset again (default applies)."""
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required"}, status=401)
        key = str(request.GET.get("key", "")).strip()
        if key not in USER_SCOPED_SETTING_KEYS:
            return JsonResponse({"error": "only per-user settings can be reset"}, status=400)
        removed, _ = AppSettings.objects.filter(key=key, owner=request.user).delete()
        return JsonResponse({"status": "ok", "key": key, "removed": bool(removed)})
