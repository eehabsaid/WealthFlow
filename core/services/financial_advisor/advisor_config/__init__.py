"""Central tunable values for every Financial Advisor service.

Each value can be overridden from Django settings (ADVISOR_<NAME>) or the
environment (WEALTHFLOW_ADVISOR_<NAME>). Defaults are documented in defaults.py.
"""

from __future__ import annotations

import json
import os

from django.conf import settings

from .defaults import _DEFAULTS as _BASE_DEFAULTS
from .defaults_overview import DEFAULTS as _OVERVIEW_DEFAULTS

_DEFAULTS = {**_BASE_DEFAULTS, **_OVERVIEW_DEFAULTS}


def _freeze(value: object) -> object:
    if isinstance(value, list):
        return tuple(_freeze(v) for v in value)
    return value


def _coerce(default: object, raw: str) -> object:
    if isinstance(default, dict):
        return json.loads(raw)
    if isinstance(default, tuple) and default and isinstance(default[0], tuple):
        return _freeze(json.loads(raw))
    if isinstance(default, tuple):
        return tuple(p.strip() for p in raw.split(",") if p.strip())
    if isinstance(default, int):
        return int(raw)
    if isinstance(default, float):
        return float(raw)
    return str(raw)


def get(name: str) -> object:
    key = name.upper()
    default = _DEFAULTS[key]
    env = os.environ.get(f"WEALTHFLOW_ADVISOR_{key}")
    if env not in (None, ""):
        return _coerce(default, env)
    return getattr(settings, f"ADVISOR_{key}", default)


def get_int(name: str) -> int:
    return int(get(name))  # type: ignore[arg-type]


def get_tuple(name: str) -> tuple[str, ...]:
    return tuple(get(name))  # type: ignore[arg-type]


def get_float(name: str) -> float:
    return float(get(name))  # type: ignore[arg-type]


def get_ints(name: str) -> tuple[int, ...]:
    value = get(name)
    if isinstance(value, (list, tuple)):
        return tuple(int(x) for x in value)
    if isinstance(value, (int, float, str)):
        return (int(value),)
    return (int(str(value)),)


def get_numbers(name: str) -> tuple[float, ...]:
    value = get(name)
    if isinstance(value, (list, tuple)):
        return tuple(float(x) for x in value)
    if isinstance(value, (int, float)):
        return (float(value),)
    return (float(str(value)),)


def get_dict(name: str) -> dict:
    return dict(get(name))  # type: ignore[arg-type]


def get_points(name: str) -> tuple[tuple[float, float], ...]:
    return tuple((float(x), float(y)) for x, y in get(name))  # type: ignore[union-attr]
