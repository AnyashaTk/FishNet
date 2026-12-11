"""Shared inference logic and command-line interface."""

import argparse

import joblib
import pandas as pd

from fishnet.features import FEATURES, extract_features
from fishnet.preprocessing import KEYS


def load_model(path):
    # Joblib/pickle may execute code. Load only locally created, trusted artifacts.
    bundle = joblib.load(path)
    if bundle["features"] != FEATURES:
        raise ValueError("Model feature schema mismatch; retrain the model")
    return bundle


def predict(frame, bundle, threshold=None):
    features = extract_features(frame)
    threshold = bundle["threshold"] if threshold is None else float(threshold)
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be between 0 and 1")
    model = bundle["model"]
    score = model.predict_proba(features[FEATURES])[:, list(model.classes_).index(1)]
    result = features[KEYS].copy()
    result["score"] = score
    result["prediction"] = (score >= threshold).astype(int)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/sample_little.csv")
    parser.add_argument("--model", default="artifacts/model.joblib")
    parser.add_argument("--output", default="predictions.csv")
    parser.add_argument("--threshold", type=float)
    args = parser.parse_args()
    result = predict(pd.read_csv(args.input), load_model(args.model), args.threshold)
    result.to_csv(args.output, index=False)
    print(f"Saved {len(result)} trajectory predictions to {args.output}")


if __name__ == "__main__":
    main()
