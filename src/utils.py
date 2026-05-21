"""Project paths and small helpers."""
from __future__ import annotations

from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def data_csv() -> Path:
    return project_root() / "data" / "Crop_recommendation.csv"


def processed_dir() -> Path:
    p = project_root() / "data" / "processed"
    p.mkdir(parents=True, exist_ok=True)
    return p


def model_path() -> Path:
    return project_root() / "models" / "crop_model.pkl"


def feature_columns() -> list[str]:
    return [
        "latitude",
        "longitude",
        "N",
        "P",
        "K",
        "temperature",
        "humidity",
        "ph",
        "rainfall",
    ]
