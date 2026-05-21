"""CLI: train model or launch the Streamlit app."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def _run_train():
    try:
        from src.model_training import train_and_save
    except ModuleNotFoundError as e:
        mod = getattr(e, "name", "unknown")
        print(f"Missing dependency: {mod}")
        print("Use the project venv or install requirements:")
        print(r"  .\venv\Scripts\python -m pip install -r requirements.txt")
        return

    meta = train_and_save()
    print("Training complete.")
    print(f"  Top-1 accuracy: {meta['accuracy']:.3f}")
    print(f"  Top-3 accuracy: {meta.get('top3_accuracy', 0.0):.3f}")
    print(f"  Top-5 accuracy: {meta.get('top5_accuracy', 0.0):.3f}")
    print(f"  Train / test: {meta['n_train']} / {meta['n_test']}")
    print(f"  Labels: {', '.join(meta['labels'])}")


def _run_app():
    app = Path(__file__).resolve().parent / "app" / "app.py"
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=False)


def main():
    p = argparse.ArgumentParser(description="Smart Crop Advisory System")
    p.add_argument("command", choices=["train", "app"], help="train model or open web UI")
    args = p.parse_args()
    if args.command == "train":
        _run_train()
    else:
        _run_app()


if __name__ == "__main__":
    main()
