"""Loads the saved regression model and turns feature rows into PM2.5 forecasts.

The classifier trained in notebook 03 is not used by the service: it was trained with the old
AQI class limits. Categories are computed from the forecast PM2.5 with the current limits
(see aqi.py), so the category and the risk score always agree.
"""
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
        self.regressor_name = meta["regressor"]
        self.regressor = joblib.load(MODELS_DIR / f"pm25_regressor{suffix}.joblib")
        self.version = version

    def explain(self, X: pd.DataFrame, top_k: int = 7) -> dict:
        """Local model contributions in µg/m³. These are associations, NOT causal effects.

        XGBoost's native pred_contribs implements TreeSHAP and sums to the *raw*
        regression output before the non-negative clipping applied by predict().
        """
        import xgboost as xgb
        frame = X[self.features]
        # sklearn wrapper uses best_iteration automatically after early stopping.
        # Match its tree range; using all trained trees gives a different number.
        end = getattr(self.regressor, "best_iteration", None)
        tree_range = (0, int(end) + 1) if end is not None else (0, 0)
        values = self.regressor.get_booster().predict(
            xgb.DMatrix(frame, feature_names=self.features), pred_contribs=True,
            iteration_range=tree_range)
        parts = values[0]
        order = np.argsort(np.abs(parts[:-1]))[::-1][:top_k]
        return {
            "method": "XGBoost TreeSHAP (native pred_contribs)",
            "baseline": round(float(parts[-1]), 2),
            "raw_prediction": round(float(parts.sum()), 2),
            "contributions": [{"feature": self.features[int(i)], "impact_ug_m3": round(float(parts[int(i)]), 2),
                               "feature_value": round(float(frame.iloc[0, int(i)]), 3)} for i in order],
            "caution": "Contributions explain the trained model, not causes or clinical risk. Correlated features share importance."
        }

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        """X has the model's feature columns and no NaN. Returns one row per input row."""
        pm = np.clip(self.regressor.predict(X[self.features]), 0, None)
        return pd.DataFrame({"pm25_pred": pm.round(1)}, index=X.index)
