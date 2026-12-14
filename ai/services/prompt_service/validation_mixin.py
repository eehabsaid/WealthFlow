"""
Input validation for AI Prompt Library create/update requests.
"""

from ai.models.ai_prompt import AIPrompt, AIPromptCategory
from ai.services.user_messages import message


class PromptValidationMixin:
    @staticmethod
    def validate_prompt_data(data, instance_id=None):
        errors = {}
        name = str(data.get("name", "") or "").strip()
        content = str(data.get("content", "") or "").strip()
        category_id = data.get("category_id")
        category_code = str(data.get("category_code", "") or "").strip()

        if not name:
            errors["name"] = message("prompt_name_required")
        elif len(name) > 255:
            errors["name"] = message("prompt_name_too_long", max=255)
        else:
            # Check duplicate name among ACTIVE prompts
            qs = AIPrompt.objects.filter(is_active=True, name__iexact=name)
            if instance_id:
                qs = qs.exclude(id=instance_id)
            if qs.exists():
                errors["name"] = message("prompt_name_duplicate", name=name)

        if not content:
            errors["content"] = message("prompt_content_required")
        elif len(content) > 10000:
            errors["content"] = message("prompt_content_too_long", max=10000)

        category = None
        if category_id:
            category = AIPromptCategory.objects.filter(id=category_id, is_active=True).first()
        elif category_code:
            category = AIPromptCategory.objects.filter(code=category_code, is_active=True).first()

        if not category:
            # Fallback to default category if exists, else error
            category = AIPromptCategory.objects.filter(code="general", is_active=True).first()
            if not category:
                category = AIPromptCategory.objects.filter(is_active=True).first()
            if not category:
                errors["category"] = message("prompt_category_required")

        return len(errors) == 0, errors, category
