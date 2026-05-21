"""Train and persist crop recommendation model."""
from __future__ import annotations

import json
import pickle

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, top_k_accuracy_score

from .data_preprocessing import build_splits
from .utils import feature_columns, model_path, processed_dir


def train_and_save(random_state: int = 42) -> dict:
    X_train, X_test, y_train, y_test, le = build_splits(random_state=random_state)

    clf = RandomForestClassifier(
        n_estimators=400,
        max_depth=24,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=-1,
        class_weight="balanced_subsample",
    )
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    y_proba = clf.predict_proba(X_test)
    acc = accuracy_score(y_test, y_pred)
    top3_acc = top_k_accuracy_score(y_test, y_proba, k=3)
    top5_acc = top_k_accuracy_score(y_test, y_proba, k=5)
    report = classification_report(
        y_test, y_pred, target_names=le.classes_, zero_division=0, output_dict=True
    )

    payload = {
        "model": clf,
        "label_encoder": le,
        "feature_names": feature_columns(),
        "accuracy": float(acc),
        "top3_accuracy": float(top3_acc),
        "top5_accuracy": float(top5_acc),
        "classification_report": report,
    }

    model_path().parent.mkdir(parents=True, exist_ok=True)
    with open(model_path(), "wb") as f:
        pickle.dump(payload, f)

    meta = {
        "accuracy": float(acc),
        "top3_accuracy": float(top3_acc),
        "top5_accuracy": float(top5_acc),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "labels": le.classes_.tolist(),
    }
    with open(processed_dir() / "training_meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return meta
