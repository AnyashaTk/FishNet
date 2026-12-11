"""Train a new, educational baseline, not a reconstruction of the old RF."""

import argparse
import json
import tomllib
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupShuffleSplit

from fishnet.features import FEATURES, extract_features
from fishnet.preprocessing import TARGET


def train(
    input_path, model_path, metrics_path, seed=42, test_size=0.25, threshold=0.5, n_estimators=100
):
    table = extract_features(pd.read_csv(input_path))
    if TARGET not in table:
        raise ValueError("Training data requires sure_tral")
    y = table[TARGET]
    splitter = GroupShuffleSplit(n_splits=20, test_size=test_size, random_state=seed)
    for tr, te in splitter.split(table, y, groups=table["ship"]):
        if y.iloc[tr].nunique() == y.iloc[te].nunique() == 2:
            break
    else:
        raise ValueError("Cannot form ship-disjoint train/test splits with both classes")
    model = RandomForestClassifier(
        n_estimators=n_estimators, random_state=seed, class_weight="balanced", n_jobs=-1
    )
    model.fit(table.iloc[tr][FEATURES], y.iloc[tr])
    scores = model.predict_proba(table.iloc[te][FEATURES])[:, list(model.classes_).index(1)]
    truth = y.iloc[te]
    pred = (scores >= threshold).astype(int)
    metrics = {
        "train_groups": len(tr),
        "test_groups": len(te),
        "train_ships": int(table.iloc[tr]["ship"].nunique()),
        "test_ships": int(table.iloc[te]["ship"].nunique()),
        "test_positive_fraction": float(truth.mean()),
        "threshold": threshold,
        "precision": float(precision_score(truth, pred, zero_division=0)),
        "recall": float(recall_score(truth, pred, zero_division=0)),
        "f1": float(f1_score(truth, pred, zero_division=0)),
        "average_precision": float(average_precision_score(truth, scores)),
        "confusion_matrix_tn_fp_fn_tp": confusion_matrix(truth, pred, labels=[0, 1])
        .ravel()
        .tolist(),
        "seed": seed,
        "n_estimators": n_estimators,
    }
    model_path, metrics_path = Path(model_path), Path(metrics_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": FEATURES, "threshold": threshold}, model_path)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/sample_little.csv")
    parser.add_argument("--model", default="artifacts/model.joblib")
    parser.add_argument("--metrics", default="artifacts/metrics.json")
    parser.add_argument("--config", default="configs/baseline.toml")
    args = parser.parse_args()
    with open(args.config, "rb") as file:
        config = tomllib.load(file)["training"]
    print(json.dumps(train(args.input, args.model, args.metrics, **config), indent=2))


if __name__ == "__main__":
    main()
