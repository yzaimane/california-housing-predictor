"""
Train a simple regressor on California housing and write artifacts for CI upload.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import joblib
import numpy as np
from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

ARTIFACT_DIR = Path(__file__).resolve().parent
MODEL_PATH = ARTIFACT_DIR / "model.joblib"
METRICS_PATH = ARTIFACT_DIR / "metrics.json"
CONFIG_PATH = ARTIFACT_DIR / "config.json"


def main() -> None:
    random.seed(42)
    np.random.seed(42)

    data = fetch_california_housing(as_frame=False)
    X = data.data
    y = data.target

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=12,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mse = float(mean_squared_error(y_test, preds))
    metrics = {
        "mse": mse,
        "rmse": float(np.sqrt(mse)),
        "r2": float(r2_score(y_test, preds)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
    }

    config = {
        "dataset": "california_housing",
        "target": "MedHouseVal",
        "features": list(data.feature_names),
        "model": "RandomForestRegressor",
        "sklearn_version": __import__("sklearn").__version__,
    }

    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    CONFIG_PATH.write_text(json.dumps(config, indent=2), encoding="utf-8")

    print(json.dumps(metrics, indent=2))
    print(f"Wrote {MODEL_PATH.name}, {METRICS_PATH.name}, {CONFIG_PATH.name}")


if __name__ == "__main__":
    main()
