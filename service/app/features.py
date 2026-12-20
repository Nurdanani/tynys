"""Feature builder for the service.

This file repeats the logic of notebooks/02_cleaning_and_features_v2.ipynb for ONE forecast
time t and ALL stations at once. Keep the two in sync: if a feature changes in the notebook,
change it here and run tests/test_feature_parity.py.
"""
import numpy as np
import pandas as pd

from .config import HISTORY_HOURS, HORIZON_HOURS, UTC_OFFSET_HOURS

# Same constants as in the notebook
MAX_PM25 = 1000
SPIKE_MULT = 10
SPIKE_MIN = 150
MAX_GAP = 3

WEATHER_COLS = ["temperature_2m", "relative_humidity_2m", "wind_speed_10m",
                "wind_direction_10m", "surface_pressure", "precipitation"]


def clean_series(s: pd.Series) -> pd.Series:
    """Clean one station's hourly PM2.5 (index = hourly UTC timestamps), as in notebook 02."""
    s = s[~s.index.duplicated()].sort_index()
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="h"))
    s = s.mask((s < 0) | (s > MAX_PM25))
    med = s.rolling(25, center=True, min_periods=5).median()
    s = s.mask((s > SPIKE_MIN) & (s > SPIKE_MULT * med))
    return s.interpolate(limit=MAX_GAP, limit_area="inside")


def clean_history(pm: pd.DataFrame, t: pd.Timestamp, lookahead: int = 0) -> pd.DataFrame:
    """pm: columns sensor_id, datetime_utc, pm25.  Returns a wide table: hours x stations,
    cleaned, on a full hourly grid ending exactly at t.
    lookahead > 0 lets the cleaning see future hours (used ONLY in tests to prove parity with
    the notebook, where cleaning ran over the whole series). In the service it is always 0."""
    start = t - pd.Timedelta(hours=HISTORY_HOURS)
    pm = pm[(pm["datetime_utc"] >= start) & (pm["datetime_utc"] <= t + pd.Timedelta(hours=lookahead))]
    grid = pd.date_range(start, t, freq="h")
    cols = {}
    for sid, g in pm.groupby("sensor_id"):
        s = g.set_index("datetime_utc")["pm25"]
        cols[sid] = clean_series(s).reindex(grid)
    return pd.DataFrame(cols, index=grid)


def build_features(pm: pd.DataFrame, weather: pd.DataFrame, stations: pd.DataFrame,
                   t: pd.Timestamp, feature_cols: list, lookahead: int = 0) -> pd.DataFrame:
    """One row per station for forecast origin t (UTC, whole hour).

    pm       : sensor_id, datetime_utc, pm25   (only data up to t is used)
    weather  : datetime_utc + WEATHER_COLS      (must cover t and t+24 h; t+24 is a forecast in live mode)
    stations : sensor_id, lat, lon
    Returns a DataFrame indexed by sensor_id with the model's feature columns in the right order.
    Rows with missing values keep NaN; the caller decides what to do with them.
    """
    t = pd.Timestamp(t)
    wide = clean_history(pm, t, lookahead)
    wide = wide[[c for c in wide.columns if c in set(stations["sensor_id"])]]
    city = wide.mean(axis=1, skipna=True)          # city-wide PM2.5 per hour

    def at(df, k):                                  # value k hours before t
        return df.loc[t - pd.Timedelta(hours=k)]

    feats = pd.DataFrame(index=wide.columns)
    feats.index.name = "sensor_id"
    feats["pm25"] = at(wide, 0)
    for k in [1, 3, 6, 12, 24, 48]:
        feats[f"pm25_lag_{k}"] = at(wide, k)
    for w in [6, 24]:
        past = wide.loc[t - pd.Timedelta(hours=w): t - pd.Timedelta(hours=1)]
        enough = past.notna().sum() >= int(w * 0.7)           # min_periods as in the notebook
        feats[f"pm25_roll_mean_{w}"] = past.mean().where(enough)
        feats[f"pm25_roll_std_{w}"] = past.std().where(enough)

    feats["city_pm25"] = at(city, 0)
    feats["pm25_minus_city"] = feats["pm25"] - feats["city_pm25"]
    for k in [3, 6, 24]:
        feats[f"city_lag_{k}"] = at(city, k)
    past6 = city.loc[t - pd.Timedelta(hours=6): t - pd.Timedelta(hours=1)]
    feats["city_roll_mean_6"] = past6.mean() if past6.notna().sum() >= 4 else np.nan

    # Weather now (t) and at the target time (t + 24 h)
    w = weather.drop_duplicates("datetime_utc").set_index("datetime_utc")
    t24 = t + pd.Timedelta(hours=HORIZON_HOURS)
    w0 = w.reindex([t]).iloc[0]
    w1 = w.reindex([t24]).iloc[0]
    feats["temperature_2m"] = w0["temperature_2m"]
    feats["relative_humidity_2m"] = w0["relative_humidity_2m"]
    feats["wind_speed_10m"] = w0["wind_speed_10m"]
    feats["wind_dir_sin"] = np.sin(np.radians(w0["wind_direction_10m"]))
    feats["wind_dir_cos"] = np.cos(np.radians(w0["wind_direction_10m"]))
    feats["surface_pressure"] = w0["surface_pressure"]
    feats["precipitation"] = w0["precipitation"]
    feats["temperature_2m_t24"] = w1["temperature_2m"]
    feats["relative_humidity_2m_t24"] = w1["relative_humidity_2m"]
    feats["wind_speed_10m_t24"] = w1["wind_speed_10m"]
    feats["wind_dir_sin_t24"] = np.sin(np.radians(w1["wind_direction_10m"]))
    feats["wind_dir_cos_t24"] = np.cos(np.radians(w1["wind_direction_10m"]))
    feats["surface_pressure_t24"] = w1["surface_pressure"]
    feats["precipitation_t24"] = w1["precipitation"]
    feats["temp_change_24"] = w1["temperature_2m"] - w0["temperature_2m"]
    feats["pressure_change_24"] = w1["surface_pressure"] - w0["surface_pressure"]
    feats["wind_speed_change_24"] = w1["wind_speed_10m"] - w0["wind_speed_10m"]

    # Time features, local time (UTC+5), taken at the forecast origin t
    local = t + pd.Timedelta(hours=UTC_OFFSET_HOURS)
    feats["hour"] = local.hour
    feats["dayofweek"] = local.dayofweek
    feats["month"] = local.month
    feats["is_weekend"] = int(local.dayofweek >= 5)
    md = local.month * 100 + local.day
    feats["is_heating_season"] = int(md >= 1015 or md <= 415)

    loc = stations.set_index("sensor_id")[["lat", "lon"]]
    feats["lat"] = loc["lat"].reindex(feats.index)
    feats["lon"] = loc["lon"].reindex(feats.index)

    return feats[feature_cols].astype(float)
