"""
Build data/Crop_recommendation.csv for ML training from data/indian_crops_catalog.csv.

For each catalog crop, samples N, P, K, temperature, humidity, pH, and rainfall
uniformly inside that row's ideal bands; latitude/longitude use the row's optional
lat/lon bands or a default India box. Labels are the catalog ``id`` (e.g. tomato, maize).

Run from project root:
    python scripts/generate_training_from_catalog.py
    python main.py train
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.indian_crop_catalog import load_indian_crops  # noqa: E402

OUT = ROOT / "data" / "Crop_recommendation.csv"

# India-wide fallbacks when CSV lat/lon are empty
DEF_LAT = (8.0, 32.0)
DEF_LON = (72.0, 88.0)


def _u(rng: random.Random, lo: float, hi: float) -> float:
    if hi <= lo:
        hi = lo + 1e-6
    return rng.uniform(lo, hi)


def _sample_features(spec: dict, rng: random.Random) -> dict:
    r = spec["ranges"]
    N = int(round(_u(rng, r["N"][0], r["N"][1])))
    P = int(round(_u(rng, r["P"][0], r["P"][1])))
    K = int(round(_u(rng, r["K"][0], r["K"][1])))
    N, P, K = max(0, min(140, N)), max(0, min(145, P)), max(0, min(205, K))
    temperature = round(_u(rng, r["temperature"][0], r["temperature"][1]), 2)
    humidity = round(_u(rng, r["humidity"][0], r["humidity"][1]), 2)
    ph = round(_u(rng, r["ph"][0], r["ph"][1]), 2)
    rainfall = round(_u(rng, r["rainfall"][0], r["rainfall"][1]), 2)
    rainfall = max(0.0, min(320.0, rainfall))

    lat_spec = spec.get("lat")
    lon_spec = spec.get("lon")
    if lat_spec:
        lat = round(_u(rng, lat_spec[0], lat_spec[1]), 5)
    else:
        lat = round(_u(rng, DEF_LAT[0], DEF_LAT[1]), 5)
    if lon_spec:
        lon = round(_u(rng, lon_spec[0], lon_spec[1]), 5)
    else:
        lon = round(_u(rng, DEF_LON[0], DEF_LON[1]), 5)
    lat = max(6.0, min(38.0, lat))
    lon = max(67.0, min(98.5, lon))

    return {
        "latitude": lat,
        "longitude": lon,
        "state": "India",
        "district": "synthetic",
        "N": N,
        "P": P,
        "K": K,
        "temperature": temperature,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall,
        "label": spec["id"],
    }


def build_dataframe(
    rng: random.Random,
    samples_per_crop: int = 200,
    noise_fraction: float = 0.12,
) -> pd.DataFrame:
    crops = load_indian_crops()
    rows: list[dict] = []
    for spec in crops:
        for i in range(samples_per_crop):
            row = _sample_features(spec, rng)
            # Mild noise: push some points slightly outside optimal band (still clipped)
            if i < int(samples_per_crop * noise_fraction):
                for key in ("N", "P", "K"):
                    bump = rng.randint(-12, 12)
                    row[key] = int(max(0, min(205 if key == "K" else 145 if key == "P" else 140, row[key] + bump)))
                row["temperature"] = round(row["temperature"] + rng.uniform(-2.5, 2.5), 2)
                row["humidity"] = round(max(10.0, min(100.0, row["humidity"] + rng.uniform(-8, 8))), 2)
                row["ph"] = round(max(4.0, min(9.0, row["ph"] + rng.uniform(-0.4, 0.4))), 2)
                row["rainfall"] = round(max(0.0, min(320.0, row["rainfall"] + rng.uniform(-35, 35))), 2)
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    rng = random.Random(42)
    df = build_dataframe(rng, samples_per_crop=200, noise_fraction=0.12)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} rows, {df['label'].nunique()} crops -> {OUT}")
    print(df["label"].value_counts().head(15))


if __name__ == "__main__":
    main()
