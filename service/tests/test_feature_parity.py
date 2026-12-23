"""The service must build the SAME features as the training notebook.
Takes random (station, time) rows from data/processed/features_v2.csv.gz, rebuilds them with
app.features and compares. Run from service/:  pytest -q"""
import numpy as np
import pandas as pd
import pytest

from app.config import DATA_DIR
from app.features import build_features
from app.model import ModelBundle
from app.providers import ReplayProvider

N_TIMES = 12


@pytest.fixture(scope="module")
def env():
    return ModelBundle(), ReplayProvider(), pd.read_csv(
        DATA_DIR / "processed" / "features_v2.csv.gz", parse_dates=["datetime_utc"])


def _compare(env, lookahead):
    model, prov, ref = env
    rng = np.random.default_rng(0)
    # The distributed demo includes a recent 200-hour sample, not the full raw archive.
    # Check parity only in the overlap and after the required 72h warm-up.
    start = prov._pm["datetime_utc"].min() + pd.Timedelta(hours=72)
    end = prov._pm["datetime_utc"].max() - pd.Timedelta(hours=24)
    pool = ref.loc[ref["datetime_utc"].between(start, end), "datetime_utc"].unique()
    assert len(pool) >= N_TIMES, "not enough overlapping prepared training and demo data"
    times = rng.choice(pool, N_TIMES, replace=False)
    bad_rows, worst, n_rows = {}, {}, 0
    for t in pd.to_datetime(times, utc=True):
        X = build_features(prov.pm25(t, lookahead), prov.weather(t), prov.stations(), t,
                           model.features, lookahead=lookahead)
        r = ref[ref["datetime_utc"] == t].set_index("sensor_id")
        common = X.index.intersection(r.index)
        n_rows += len(common)
        for c in model.features:
            a, b = X.loc[common, c], r.loc[common, c]
            ok = a.notna() & b.notna()
            d = (a[ok] - b[ok]).abs()
            bad_rows[c] = bad_rows.get(c, 0) + int((d > 0.01).sum())
            worst[c] = max(worst.get(c, 0.0), float(d.max()) if len(d) else 0.0)
    assert n_rows > 100
    return bad_rows, worst, n_rows


def test_code_parity_with_notebook(env):
    """Strict: when cleaning may see future hours (as in the notebook), ALL features are identical."""
    bad_rows, worst, _ = _compare(env, lookahead=24)
    assert not {c: v for c, v in bad_rows.items() if v}, bad_rows


def test_realtime_difference_is_small(env):
    """Real time: gaps of 1-3 h right before t cannot be interpolated (future is unknown), so a few
    city-wide / rolling features differ slightly from the training table. Must stay small."""
    bad_rows, worst, _ = _compare(env, lookahead=0)
    edge = {"pm25_lag_1", "pm25_roll_mean_6", "pm25_roll_std_6", "pm25_roll_mean_24", "pm25_roll_std_24",
            "city_pm25", "pm25_minus_city", "city_lag_3", "city_roll_mean_6"}
    assert all(v == 0 for c, v in bad_rows.items() if c not in edge), bad_rows
    # One-hour lag can differ more when the historical preprocessing filled a
    # missing measurement with future context unavailable during live inference.
    limits = {"pm25_lag_1": 20.0, "pm25_roll_mean_6": 4.0,
              "pm25_roll_std_6": 5.0, "pm25_roll_std_24": 3.0}
    assert all(worst[c] <= limits.get(c, 2.0) for c in edge), {c: worst[c] for c in edge}


def test_predictions_match_training_table(env):
    model, prov, ref = env
    t = (prov._pm["datetime_utc"].max() - pd.Timedelta(hours=25)).floor("h")
    X = build_features(prov.pm25(t), prov.weather(t), prov.stations(), t, model.features).dropna()
    r = ref[ref["datetime_utc"] == t].set_index("sensor_id")
    common = X.index.intersection(r.index)
    p1 = model.predict(X.loc[common])["pm25_pred"]
    p2 = np.clip(model.regressor.predict(r.loc[common, model.features]), 0, None).round(1)
    assert np.abs(p1.to_numpy() - p2).max() < 2.0   # tiny feature differences only
