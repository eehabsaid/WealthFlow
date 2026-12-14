"""
AI Tool Execution — validate_and_execute_tool orchestrator.

NOTE (200-line file convention): part of the ai/services/tools/
package. Tool-specific parameter rules live in validation_rules.py. If this
file grows past 200 lines, split it further within this package.
"""

from __future__ import annotations

import datetime
import logging
import time
from typing import Any

from ai.services.tools.defs import AI_TOOL_REGISTRY
from ai.packs import registry as packs_registry
from ai.services.tools.rejections import make_rejection
from ai.services.tools.schema_validation import coerce_and_validate
from ai.services.tools.permissions import resolve_granted_tier, tool_allowed_at_tier, tool_tier
from ai.services.user_messages import message

logger = logging.getLogger(__name__)


def validate_and_execute_tool(
    tool_name: str,
    params: dict[str, Any] | None,
    user: Any,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Validate tool execution request against 5 mandatory security rules in order:
    1. Tool Registry Check: Unknown tool name -> REJECT
    2. Parameters Schema Check: Invalid/missing/wrong-typed params -> REJECT
    3. Authenticated User Check: Anonymous execution -> REJECT
    4. Authorization Check: Active user auth permission -> REJECT
    5. Business Rules Check: Underlying model/service business rule -> REJECT

    Returns (audit_record, tool_result) tuple.
    Audit record contains:
        - tool: str
        - timestamp: str (ISO format)
        - status: "success" | "failed" | "rejected"
        - duration_ms: int
        - rejection_reason: str (optional)
        - arguments: dict
    Must NEVER put raw exception strings or stack traces into audit record.
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    clean_name = str(tool_name or "").strip()
    clean_params = params if isinstance(params, dict) else {}

    # Rule 1: Tool Registry Name Check
    if clean_name not in AI_TOOL_REGISTRY:
        return make_rejection(clean_name or "unknown", timestamp, clean_params, f"Unknown tool '{clean_name}'")

    tool_def = AI_TOOL_REGISTRY[clean_name]

    fn_schema = tool_def["schema"]["function"]["parameters"]
    required_fields = fn_schema.get("required", [])

    # Rule 2: Parameters Schema Validation (required fields, then declared types/enums;
    # unambiguous string->bool/int/list coercion happens here, see schema_validation.py)
    for field in required_fields:
        if field not in clean_params or clean_params[field] is None:
            return make_rejection(clean_name, timestamp, clean_params, message("tool_missing_param", field=field))

    clean_params, type_error = coerce_and_validate(fn_schema, clean_params)
    if type_error:
        return make_rejection(clean_name, timestamp, clean_params, type_error)

    tool_specific_rejection = None
    for validator in packs_registry().param_validators:
        tool_specific_rejection = validator(clean_name, clean_params, timestamp)
        if tool_specific_rejection:
            break
    if tool_specific_rejection is not None:
        return tool_specific_rejection

    # Rule 3: Authenticated User Check
    if not user or not getattr(user, "is_authenticated", False):
        return make_rejection(clean_name, timestamp, clean_params, message("tool_auth_required"))

    # Rule 4: Authorization Check
    if not getattr(user, "is_active", True):
        return make_rejection(clean_name, timestamp, clean_params, message("tool_account_inactive"))

    # Rule 5: business rules supplied by packs (e.g. an event schema inside create_scenario)
    for validator in packs_registry().business_validators:
        rejection = validator(clean_name, clean_params, timestamp)
        if rejection:
            return rejection

    # Global permission-tier enforcement (evaluated after parameters & auth checks).
    # See permissions.py: read/execute/modify, each including the tiers below it.
    granted_tier = resolve_granted_tier(user=user)
    required_tier = tool_tier(tool_def)
    if not tool_allowed_at_tier(required_tier, granted_tier):
        reason = f"Requires '{required_tier}' permission; AI is currently granted '{granted_tier}'."
        if granted_tier == "read":
            # Preserve the exact legacy wording anything already matching on it expects.
            reason += " Global AI settings enforce read-only mode."
        return make_rejection(clean_name, timestamp, clean_params, reason)

    # Validation passed -> Execute handler with duration tracking
    start_time = time.perf_counter()
    handler = tool_def["handler"]

    try:
        result_data = handler(user=user, params=clean_params)
        elapsed_ms = int((time.perf_counter() - start_time) * 1000)
        audit = {
            "tool": clean_name,
            "timestamp": timestamp,
            "status": "success",
            "duration_ms": elapsed_ms,
            "arguments": clean_params,
        }
        return audit, {"ok": True, "data": result_data}
    except Exception as exc:
        elapsed_ms = int((time.perf_counter() - start_time) * 1000)
        logger.warning("Tool '%s' execution failed: %s", clean_name, exc, exc_info=True)
        audit = {
            "tool": clean_name,
            "timestamp": timestamp,
            "status": "failed",
            "duration_ms": elapsed_ms,
            "rejection_reason": "Execution error",
            "arguments": clean_params,
        }
        return audit, {"ok": False, "error": "Tool execution failed"}

