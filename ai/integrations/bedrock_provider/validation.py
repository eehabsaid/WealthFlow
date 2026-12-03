"""Validation helpers shared by WealthFlow AI and the Coding Agent."""

from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

_REGION = re.compile(r"^[a-z]{2}(?:-[a-z0-9]+)+-\d+$")
_AWS_HOST = re.compile(
    r"^bedrock-runtime(?:-fips)?\.([a-z0-9-]+)\."
    r"(?:amazonaws\.com(?:\.cn)?|api\.aws)$"
)


def validate_bedrock_endpoint(region: str, endpoint: str) -> str:
    """Return a normalized endpoint or raise a clear configuration error."""
    region = str(region or "").strip().lower()
    if not _REGION.fullmatch(region):
        raise ValueError("Enter a valid AWS region, such as us-east-1.")

    endpoint = str(endpoint or "").strip()
    if not endpoint:
        suffix = "amazonaws.com.cn" if region.startswith("cn-") else "amazonaws.com"
        return f"https://bedrock-runtime.{region}.{suffix}"

    try:
        parsed = urlsplit(endpoint)
        hostname = parsed.hostname
        parsed.port
    except ValueError as exc:
        raise ValueError("Enter a valid Bedrock HTTPS endpoint URL.") from exc

    if (
        parsed.scheme.lower() != "https"
        or not hostname
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "The Bedrock endpoint must be an HTTPS URL without credentials, query, or fragment."
        )

    aws_match = _AWS_HOST.fullmatch(hostname.lower())
    if aws_match and aws_match.group(1) != region:
        raise ValueError(
            "The Bedrock endpoint region must match the configured AWS region."
        )
    return endpoint.rstrip("/")


def json_object(value, field_name: str) -> dict:
    """Parse an optional JSON object field without silently accepting malformed input."""
    if value in (None, ""):
        return {}
    if isinstance(value, dict):
        return value
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a JSON object.")
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{field_name} must be valid JSON.") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"{field_name} must be a JSON object.")
    return parsed
