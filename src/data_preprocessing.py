"""Load crop data, clean, and persist train/test splits."""
from __future__ import annotations

import json

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from .utils import data_csv, feature_columns, processed_dir


def load_raw() -> pd.DataFrame:
    path = data_csv()
    if not path.exists() or path.stat().st_size == 0:
        raise FileNotFoundError(
            f"Missing or empty dataset: {path}. Expected columns {feature_columns()}, label, "
            "and optional state, district. Build from catalog: "
            "python scripts/generate_training_from_catalog.py"
        )
    df = pd.read_csv(path)
    required = feature_columns() + ["label"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"CSV missing columns: {missing}")
    return df


def build_splits(test_size: float = 0.2, random_state: int = 42):
    df = load_raw()
    df = df.dropna()
    X = df[feature_columns()]
    y = df["label"].astype(str)

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=test_size, random_state=random_state, stratify=y_enc
    )

    out = processed_dir()
    X_train.to_csv(out / "X_train.csv", index=False)
    X_test.to_csv(out / "X_test.csv", index=False)
    pd.Series(y_train).to_csv(out / "y_train.csv", index=False, header=["label"])
    pd.Series(y_test).to_csv(out / "y_test.csv", index=False, header=["label"])
    with open(out / "label_classes.json", "w", encoding="utf-8") as f:
        json.dump(le.classes_.tolist(), f)

    return X_train, X_test, y_train, y_test, le
