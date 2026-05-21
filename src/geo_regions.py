"""Named reference points across **India** for nearest-location hints in the UI (includes South India, e.g. Bengaluru)."""
from __future__ import annotations

import math
from typing import NamedTuple


class Ref(NamedTuple):
    label: str
    lat: float
    lon: float


# Approximate centroids — same spirit as scripts/generate_india_crop_dataset.ps1
REFS: tuple[Ref, ...] = (
    Ref("Visakhapatnam, Andhra Pradesh", 17.6868, 83.2185),
    Ref("Kakinada, Andhra Pradesh", 16.9891, 82.2475),
    Ref("Rajahmundry, Andhra Pradesh", 17.0005, 81.8040),
    Ref("Vijayawada, Andhra Pradesh", 16.5062, 80.6480),
    Ref("Guntur, Andhra Pradesh", 16.3067, 80.4365),
    Ref("Eluru, Andhra Pradesh", 16.7107, 81.0952),
    Ref("Nellore, Andhra Pradesh", 14.4426, 79.9865),
    Ref("Ongole, Andhra Pradesh", 15.5057, 80.0499),
    Ref("Tirupati, Andhra Pradesh", 13.6288, 79.4192),
    Ref("Madanapalle, Andhra Pradesh", 13.5500, 78.5030),
    Ref("Chittoor, Andhra Pradesh", 13.2171, 79.1003),
    Ref("Anantapur, Andhra Pradesh", 14.6819, 77.6006),
    Ref("Kadapa, Andhra Pradesh", 14.4673, 78.8242),
    Ref("Kurnool, Andhra Pradesh", 15.8281, 78.0373),
    Ref("Hyderabad, Telangana", 17.3850, 78.4867),
    Ref("Kochi, Kerala", 9.9312, 76.2673),
    Ref("Bengaluru, Karnataka", 12.9716, 77.5946),
    Ref("Coimbatore, Tamil Nadu", 11.0168, 76.9558),
    Ref("Pune, Maharashtra", 18.5204, 73.8567),
    Ref("Ahmedabad, Gujarat", 23.0225, 72.5714),
    Ref("Lucknow, Uttar Pradesh", 26.8467, 80.9462),
    Ref("Kolkata, West Bengal", 22.5726, 88.3639),
    Ref("Bhubaneswar, Odisha", 20.2961, 85.8245),
    Ref("Guwahati, Assam", 26.1445, 91.7362),
    Ref("Jaipur, Rajasthan", 26.9124, 75.7873),
    Ref("Ludhiana, Punjab", 30.9010, 75.8573),
)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def nearest_reference(latitude: float, longitude: float) -> tuple[str, float]:
    best = REFS[0]
    best_km = haversine_km(latitude, longitude, best.lat, best.lon)
    for ref in REFS[1:]:
        d = haversine_km(latitude, longitude, ref.lat, ref.lon)
        if d < best_km:
            best, best_km = ref, d
    return best.label, best_km


def india_bounds_ok(latitude: float, longitude: float) -> bool:
    return 6.0 <= latitude <= 38.0 and 67.0 <= longitude <= 98.5
