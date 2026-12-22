"""Command-line entry point. Run from the repository root."""
import argparse
import json
from pathlib import Path

import joblib

from src.data import load_customers
from src.model import score_customers, train_model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "predict"])
    parser.add_argument("--data", default="data")
    parser.add_argument("--artifacts", default="artifacts")
    parser.add_argument("--model", default="forest",
                        choices=["linear", "forest", "knn", "adaboost", "xgboost", "voting"])
    args = parser.parse_args()
    customers = load_customers(args.data)
    artifacts = Path(args.artifacts)
    artifacts.mkdir(parents=True, exist_ok=True)
    if args.action == "train":
        pipeline, metrics = train_model(customers, args.model)
        joblib.dump(pipeline, artifacts / "model.joblib")
        (artifacts / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        print(json.dumps(metrics, indent=2))
    else:
        pipeline = joblib.load(artifacts / "model.joblib")
        predictions = score_customers(pipeline, customers)
        predictions.to_csv(artifacts / "predictions.csv", index=False)
        print(f"Saved {len(predictions)} predictions")


if __name__ == "__main__":
    main()
