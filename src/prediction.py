"""Load saved model and predict crop from soil/climate features."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from .utils import feature_columns, model_path


def load_bundle(path: Path | None = None):
    p = path or model_path()
    if not p.exists():
        raise FileNotFoundError(f"No trained model at {p}. Run training first.")
    with open(p, "rb") as f:
        return pickle.load(f)


def predict_row(features: dict, bundle=None) -> tuple[str, np.ndarray]:
    bundle = bundle or load_bundle()
    clf = bundle["model"]
    le: object = bundle["label_encoder"]
    names = bundle.get("feature_names") or feature_columns()
    X = pd.DataFrame([{k: features[k] for k in names}])
    proba = clf.predict_proba(X)[0]
    idx = int(np.argmax(proba))
    label = le.inverse_transform([idx])[0]
    return str(label), proba


def predict_batch(df: pd.DataFrame, bundle=None) -> pd.DataFrame:
    bundle = bundle or load_bundle()
    clf = bundle["model"]
    le = bundle["label_encoder"]
    names = bundle.get("feature_names") or feature_columns()
    X = df[names]
    pred_idx = clf.predict(X)
    labels = le.inverse_transform(pred_idx)
    out = df.copy()
    out["predicted_crop"] = labels
    return out
