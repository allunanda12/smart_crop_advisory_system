"""
Legacy: ~10 crops + regional zones. For **all catalog crops** from ideal NPK/weather bands,
use instead: ``python scripts/generate_training_from_catalog.py`` then ``python main.py train``.

Build Crop_recommendation.csv with latitude/longitude across India (AP-heavy).
Run from project root: python scripts/generate_india_crop_dataset.py
"""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "Crop_recommendation.csv"

# zone -> crops commonly grown in that environment (India / AP context)
ZONE_CROPS = {
    "coastal_humid": ["rice", "banana", "blackgram", "maize"],
    "river_delta": ["rice", "maize", "pigeonpeas", "blackgram"],
    "semi_arid_deccan": ["pigeonpeas", "maize", "chickpea", "kidneybeans", "lentil", "mango"],
    "western_dry": ["pomegranate", "chickpea", "maize", "mango"],
    "northern_plain": ["chickpea", "lentil", "maize", "kidneybeans", "rice"],
    "northeast_humid": ["rice", "maize", "pigeonpeas", "kidneybeans"],
    "tropical_hill": ["banana", "blackgram", "maize", "rice"],
}

REGIONS = [
    # Andhra Pradesh
    {"state": "Andhra Pradesh", "district": "Visakhapatnam", "lat": 17.6868, "lon": 83.2185, "zone": "coastal_humid"},
    {"state": "Andhra Pradesh", "district": "Kakinada", "lat": 16.9891, "lon": 82.2475, "zone": "coastal_humid"},
    {"state": "Andhra Pradesh", "district": "Rajahmundry", "lat": 17.0005, "lon": 81.8040, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Vijayawada", "lat": 16.5062, "lon": 80.6480, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Guntur", "lat": 16.3067, "lon": 80.4365, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Eluru", "lat": 16.7107, "lon": 81.0952, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Nellore", "lat": 14.4426, "lon": 79.9865, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Ongole", "lat": 15.5057, "lon": 80.0499, "zone": "river_delta"},
    {"state": "Andhra Pradesh", "district": "Tirupati", "lat": 13.6288, "lon": 79.4192, "zone": "semi_arid_deccan"},
    {"state": "Andhra Pradesh", "district": "Anantapur", "lat": 14.6819, "lon": 77.6006, "zone": "semi_arid_deccan"},
    {"state": "Andhra Pradesh", "district": "Kadapa", "lat": 14.4673, "lon": 78.8242, "zone": "semi_arid_deccan"},
    {"state": "Andhra Pradesh", "district": "Kurnool", "lat": 15.8281, "lon": 78.0373, "zone": "semi_arid_deccan"},
    # Neighbouring / India
    {"state": "Telangana", "district": "Hyderabad", "lat": 17.3850, "lon": 78.4867, "zone": "semi_arid_deccan"},
    {"state": "Telangana", "district": "Warangal", "lat": 17.9689, "lon": 79.5941, "zone": "semi_arid_deccan"},
    {"state": "Karnataka", "district": "Bengaluru", "lat": 12.9716, "lon": 77.5946, "zone": "semi_arid_deccan"},
    {"state": "Karnataka", "district": "Mysuru", "lat": 12.2958, "lon": 76.6394, "zone": "tropical_hill"},
    {"state": "Tamil Nadu", "district": "Coimbatore", "lat": 11.0168, "lon": 76.9558, "zone": "tropical_hill"},
    {"state": "Tamil Nadu", "district": "Madurai", "lat": 9.9252, "lon": 78.1198, "zone": "semi_arid_deccan"},
    {"state": "Maharashtra", "district": "Nashik", "lat": 19.9975, "lon": 73.7898, "zone": "western_dry"},
    {"state": "Maharashtra", "district": "Pune", "lat": 18.5204, "lon": 73.8567, "zone": "semi_arid_deccan"},
    {"state": "Madhya Pradesh", "district": "Indore", "lat": 22.7196, "lon": 75.8577, "zone": "semi_arid_deccan"},
    {"state": "Gujarat", "district": "Ahmedabad", "lat": 23.0225, "lon": 72.5714, "zone": "western_dry"},
    {"state": "Punjab", "district": "Ludhiana", "lat": 30.9010, "lon": 75.8573, "zone": "northern_plain"},
    {"state": "West Bengal", "district": "Kolkata", "lat": 22.5726, "lon": 88.3639, "zone": "northeast_humid"},
    {"state": "Odisha", "district": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245, "zone": "northeast_humid"},
    {"state": "Assam", "district": "Guwahati", "lat": 26.1445, "lon": 91.7362, "zone": "northeast_humid"},
    {"state": "Bihar", "district": "Patna", "lat": 25.5941, "lon": 85.1376, "zone": "northern_plain"},
    {"state": "Uttar Pradesh", "district": "Lucknow", "lat": 26.8467, "lon": 80.9462, "zone": "northern_plain"},
    {"state": "Rajasthan", "district": "Jaipur", "lat": 26.9124, "lon": 75.7873, "zone": "western_dry"},
    {"state": "Kerala", "district": "Kochi", "lat": 9.9312, "lon": 76.2673, "zone": "coastal_humid"},
]

CROPS = {
    "rice": {"base": (85, 42, 42, 24.0, 82.0, 6.2, 210), "scales": (8, 6, 6, 2.0, 5.0, 0.35, 25.0)},
    "maize": {"base": (90, 55, 25, 23.0, 65.0, 6.0, 105), "scales": (8, 6, 5, 2.5, 6.0, 0.35, 22.0)},
    "chickpea": {"base": (46, 68, 86, 20.0, 68.0, 7.1, 80), "scales": (6, 6, 6, 1.5, 4.0, 0.4, 12.0)},
    "kidneybeans": {"base": (26, 58, 22, 22.0, 68.0, 6.1, 90), "scales": (5, 5, 4, 2.0, 4.0, 0.4, 10.0)},
    "pigeonpeas": {"base": (24, 76, 24, 29.0, 68.0, 6.0, 115), "scales": (5, 6, 4, 2.5, 4.0, 0.35, 15.0)},
    "blackgram": {"base": (41, 79, 54, 28.5, 68.0, 7.0, 68), "scales": (6, 5, 6, 2.0, 4.0, 0.4, 10.0)},
    "lentil": {"base": (24, 62, 24, 22.0, 68.0, 6.2, 52), "scales": (5, 5, 4, 2.0, 4.0, 0.35, 8.0)},
    "pomegranate": {"base": (29, 50, 46, 22.0, 91.0, 6.1, 50), "scales": (5, 5, 5, 2.0, 4.0, 0.4, 8.0)},
    "banana": {"base": (108, 85, 52, 28.5, 76.0, 6.1, 108), "scales": (10, 8, 6, 2.0, 4.0, 0.3, 15.0)},
    "mango": {"base": (24, 32, 38, 31.0, 52.0, 5.7, 45), "scales": (5, 4, 4, 2.5, 5.0, 0.35, 6.0)},
}


def _jitter(rng: random.Random, base: tuple, scales: tuple) -> tuple:
    return tuple(b + rng.uniform(-s, s) for b, s in zip(base, scales))


def build_rows(rng: random.Random, rows_per_crop_region: int = 8) -> list[dict]:
    rows: list[dict] = []
    for reg in REGIONS:
        crops = ZONE_CROPS[reg["zone"]]
        for crop in crops:
            spec = CROPS[crop]
            base = spec["base"]
            scales = spec["scales"]
            for _ in range(rows_per_crop_region):
                raw = _jitter(rng, base, scales)
                N, P, K = int(max(0, round(raw[0]))), int(max(0, round(raw[1]))), int(max(0, round(raw[2])))
                t, h, ph, rain = round(raw[3], 2), round(raw[4], 2), round(raw[5], 2), round(raw[6], 2)
                lat = reg["lat"] + rng.uniform(-0.1, 0.1)
                lon = reg["lon"] + rng.uniform(-0.1, 0.1)
                rows.append(
                    {
                        "latitude": round(lat, 5),
                        "longitude": round(lon, 5),
                        "state": reg["state"],
                        "district": reg["district"],
                        "N": N,
                        "P": P,
                        "K": K,
                        "temperature": t,
                        "humidity": h,
                        "ph": ph,
                        "rainfall": rain,
                        "label": crop,
                    }
                )
    return rows


def main():
    rng = random.Random(42)
    rows = build_rows(rng, rows_per_crop_region=8)
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} rows to {OUT}")
    ap = df[df["state"] == "Andhra Pradesh"]
    print(f"Andhra Pradesh rows: {len(ap)}")
    print(df["label"].value_counts())


if __name__ == "__main__":
    main()
