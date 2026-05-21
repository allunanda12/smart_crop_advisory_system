"""
Indian crop catalog for soil/weather fit scoring.

**Source of truth:** ``data/indian_crops_catalog.csv`` — add or edit crops there
(UTF-8). Regenerate the file from the embedded table with::

    python scripts/build_indian_crops_csv.py

The training CSV uses **normalized keys** (e.g. ``pigeonpeas``) for the sklearn
model; the catalog CSV uses column ``model`` only when that key matches a trained
class. Display names are ``name_en`` / ``name_hi``.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from .utils import project_root

_CSV_REL = Path("data") / "indian_crops_catalog.csv"


def catalog_csv_path() -> Path:
    return project_root() / _CSV_REL


def _opt_float_pair(row: dict[str, str], a: str, b: str) -> tuple[float, float] | None:
    x = (row.get(a) or "").strip()
    y = (row.get(b) or "").strip()
    if not x or not y:
        return None
    return (float(x), float(y))


def _row_to_spec(row: dict[str, str]) -> dict[str, Any]:
    mid = (row.get("model") or "").strip()
    spec: dict[str, Any] = {
        "id": row["id"].strip(),
        "category": row["category"].strip(),
        "model": mid if mid else None,
        "i18n": {
            "en": (row.get("name_en") or row["id"]).strip(),
            "hi": (row.get("name_hi") or "").strip() or (row.get("name_en") or row["id"]).strip(),
        },
        "ranges": {
            "N": (float(row["n_lo"]), float(row["n_hi"])),
            "P": (float(row["p_lo"]), float(row["p_hi"])),
            "K": (float(row["k_lo"]), float(row["k_hi"])),
            "temperature": (float(row["temp_lo"]), float(row["temp_hi"])),
            "humidity": (float(row["hum_lo"]), float(row["hum_hi"])),
            "ph": (float(row["ph_lo"]), float(row["ph_hi"])),
            "rainfall": (float(row["rain_lo"]), float(row["rain_hi"])),
        },
    }
    lat = _opt_float_pair(row, "lat_lo", "lat_hi")
    if lat is not None:
        spec["lat"] = lat
    lon = _opt_float_pair(row, "lon_lo", "lon_hi")
    if lon is not None:
        spec["lon"] = lon
    return spec


def load_indian_crops(path: Path | None = None) -> list[dict[str, Any]]:
    """Load crop specs from CSV. Raises if file is missing or a row is invalid."""
    p = path or catalog_csv_path()
    if not p.exists():
        raise FileNotFoundError(
            f"Missing {p}. Run: python scripts/build_indian_crops_csv.py "
            "or create data/indian_crops_catalog.csv (see header row for columns)."
        )
    out: list[dict[str, Any]] = []
    with p.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            if not row.get("id") or not str(row["id"]).strip():
                continue
            try:
                out.append(_row_to_spec(row))
            except (KeyError, ValueError) as e:
                raise ValueError(f"Invalid row {i} in {p}: {row!r}") from e
    if not out:
        raise ValueError(f"No crop rows in {p}")
    return out


INDIAN_CROPS: list[dict[str, Any]] = load_indian_crops()

CATEGORY_LABEL_EN: dict[str, str] = {
    "cereals": "🌾 Cereals",
    "pulses": "🌱 Pulses",
    "oilseeds": "🌻 Oilseeds",
    "cash": "💰 Cash crops",
    "plantation": "🌿 Plantation",
    "fruits": "🍎 Fruits",
    "vegetables": "🥦 Vegetables",
    "spices": "🌶️ Spices",
    "flowers": "🌸 Flowers",
    "fodder": "🌾 Fodder",
}

CATEGORY_LABEL_HI: dict[str, str] = {
    "cereals": "🌾 अनाज",
    "pulses": "🌱 दालें",
    "oilseeds": "🌻 तिलहन",
    "cash": "💰 नकदी फसलें",
    "plantation": "🌿 बागान",
    "fruits": "🍎 फल",
    "vegetables": "🥦 सब्जियाँ",
    "spices": "🌶️ मसाले",
    "flowers": "🌸 फूल",
    "fodder": "🌾 चारा",
}


def category_label(lang: str, cat: str) -> str:
    if lang == "hi":
        return CATEGORY_LABEL_HI.get(cat, CATEGORY_LABEL_EN.get(cat, cat))
    return CATEGORY_LABEL_EN.get(cat, cat)


def catalog_display_name(lang: str, crop_id: str) -> str | None:
    """English or Hindi display string from catalog for a crop ``id`` (model label)."""
    k = crop_id.strip().lower().replace(" ", "_")
    for s in INDIAN_CROPS:
        if s["id"] != k:
            continue
        if lang == "hi":
            return s["i18n"]["hi"]
        return s["i18n"]["en"]
    return None
