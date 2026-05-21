"""Score crops from :mod:`indian_crop_catalog` against soil & weather inputs.

Ideal ranges are approximate agronomic bands for Indian conditions. They complement
the ML model (which only knows its training labels) with a transparent, name-friendly
catalog the UI can rank for any listed crop.
"""
from __future__ import annotations

import math
from typing import Any

from .indian_crop_catalog import INDIAN_CROPS

_FEAT_KEYS = ("N", "P", "K", "temperature", "humidity", "ph", "rainfall")


def _dim_score(value: float, opt_lo: float, opt_hi: float, pad_ratio: float = 0.45) -> float:
    if opt_hi < opt_lo:
        opt_lo, opt_hi = opt_hi, opt_lo
    span = max(opt_hi - opt_lo, 1e-6)
    pad = span * pad_ratio
    hard_lo, hard_hi = opt_lo - pad, opt_hi + pad
    if value < hard_lo or value > hard_hi:
        return 0.0
    if opt_lo <= value <= opt_hi:
        return 1.0
    if value < opt_lo:
        return max(0.0, (value - hard_lo) / (opt_lo - hard_lo))
    return max(0.0, (hard_hi - value) / (hard_hi - opt_hi))


def _gmean(values: list[float]) -> float:
    if not values:
        return 0.0
    logs = [math.log(max(v, 1e-9)) for v in values]
    return float(math.exp(sum(logs) / len(logs)))


def _base_score(feats: dict[str, float], spec: dict[str, Any]) -> float:
    parts: list[float] = []
    r = spec["ranges"]
    for k in _FEAT_KEYS:
        lo, hi = r[k]
        parts.append(_dim_score(float(feats[k]), lo, hi))
    lat = spec.get("lat")
    if lat is not None:
        lo, hi = lat
        parts.append(_dim_score(float(feats["latitude"]), lo, hi))
    lon = spec.get("lon")
    if lon is not None:
        lo, hi = lon
        parts.append(_dim_score(float(feats["longitude"]), lo, hi))
    return _gmean(parts)


def _model_multiplier(spec: dict[str, Any], classes: Any, proba: Any) -> float:
    m = spec.get("model")
    if not m:
        return 1.0
    want = str(m).strip().lower().replace(" ", "_")
    for i, c in enumerate(classes):
        if str(c).strip().lower().replace(" ", "_") == want:
            return 1.0 + 0.4 * float(proba[i])
    return 1.0


def rank_catalog(
    feats: dict[str, float],
    *,
    classes: Any,
    proba: Any,
    top_n: int = 18,
) -> list[tuple[str, float, str, dict[str, Any]]]:
    """Return ``(crop_id, score_0_1, category, spec)`` sorted by score descending."""
    rows: list[tuple[str, float, str, dict[str, Any]]] = []
    for spec in INDIAN_CROPS:
        raw = _base_score(feats, spec) * _model_multiplier(spec, classes, proba)
        rows.append((spec["id"], min(1.0, raw), spec["category"], spec))
    rows.sort(key=lambda x: x[1], reverse=True)
    return rows[:top_n]
