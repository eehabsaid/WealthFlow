"""Small numeric helpers shared by the advisor scoring code."""
from __future__ import annotations

from typing import Sequence


def piecewise(x: float, points: Sequence[tuple[float, float]]) -> float:
    """Linear interpolation through ascending (x, y) points, clamped at both ends (no cliffs)."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def concentration_score(pct: float, threshold: float, good_score: float) -> float:
    """good_score up to the threshold, then rising continuously to 100 at 100% concentration."""
    if pct <= threshold:
        return good_score
    return min(100.0, good_score + (pct - threshold) / (1.0 - threshold) * (100.0 - good_score))
