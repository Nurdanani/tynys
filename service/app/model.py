"""Loads the saved models and turns feature rows into forecasts."""
import json

import joblib
import numpy as np
import pandas as pd

from .config import MODELS_DIR, MODEL_VERSION


class ModelBundle:
    def __init__(self, version: str = MODEL_VERSION):
        suffix = "" if version == "v1" else f"_{version}"
        meta = json.loads((MODELS_DIR / f"meta{suffix}.json").read_text())
        self.features = meta["features"]
        self.classes = meta["class_order"]
        self.bins = meta["bins"]
        self.regressor_name = meta["regressor"]
        self.classifier_name = meta["classifier"]
        self.regressor = joblib.load(MODELS_DIR / f"pm25_regressor{suffix}.joblib")
        self.classifier = joblib.load(MODELS_DIR / f"aqi_classifier{suffix}.joblib")
        self.version = version

    def pm25_to_class(self, values) -> np.ndarray:
        return pd.cut(np.clip(values, 0, None), bins=self.bins, labels=False).astype(int)

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        """X has the model's feature columns and no NaN. Returns one row per input row."""
        pm = np.clip(self.regressor.predict(X[self.features]), 0, None)
        proba = self.classifier.predict_proba(X[self.features])
        cls = proba.argmax(axis=1)
        out = pd.DataFrame({
            "pm25_pred": pm.round(1),
            "category_regression": [self.classes[i] for i in self.pm25_to_class(pm)],
            "category_classifier": [self.classes[i] for i in cls],
        }, index=X.index)
        for i, name in enumerate(self.classes):
            out[f"p_{i}"] = proba[:, i].round(3)
        return out
