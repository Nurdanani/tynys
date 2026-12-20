"""Data providers. The API only talks to this interface, so replay (offline, for development
and tests) and live (OpenAQ + Open-Meteo forecast) can be swapped with one setting."""
from typing import Protocol

import pandas as pd

from .config import DATA_DIR, HORIZON_HOURS
from .features import WEATHER_COLS


class DataProvider(Protocol):
    def stations(self) -> pd.DataFrame: ...                         # sensor_id, name, lat, lon
    def pm25(self, t: pd.Timestamp) -> pd.DataFrame: ...            # sensor_id, datetime_utc, pm25 (<= t)
    def weather(self, t: pd.Timestamp) -> pd.DataFrame: ...         # covers t .. t + 24 h
    def latest_time(self) -> pd.Timestamp: ...                      # newest usable forecast origin


class ReplayProvider:
    """Replays the collected CSV files as if `t` was 'now'. Used for development and tests.
    PM2.5 after t is hidden. Weather after t is the 'forecast' (here: the archive value)."""

    mode = "replay"
    version = 0

    def __init__(self, data_dir=DATA_DIR):
        self._stations = pd.read_csv(data_dir / "interim" / "stations_selected.csv")[
            ["sensor_id", "name", "lat", "lon"]]
        raw = pd.read_csv(data_dir / "interim" / "pm25_weather_raw.csv",
                          usecols=["sensor_id", "datetime_utc", "pm25"], parse_dates=["datetime_utc"])
        self._pm = raw[raw["sensor_id"].isin(self._stations["sensor_id"])].reset_index(drop=True)
        self._weather = pd.read_csv(data_dir / "raw" / "weather_hourly.csv", parse_dates=["datetime_utc"])

    def stations(self):
        return self._stations

    def pm25(self, t, lookahead: int = 0):
        return self._pm[self._pm["datetime_utc"] <= t + pd.Timedelta(hours=lookahead)]

    def weather(self, t):
        w = self._weather
        return w[w["datetime_utc"] <= t + pd.Timedelta(hours=HORIZON_HOURS)][["datetime_utc"] + WEATHER_COLS]

    def latest_time(self):
        return self._weather["datetime_utc"].max() - pd.Timedelta(hours=HORIZON_HOURS)


def get_provider(mode: str) -> DataProvider:
    if mode == "replay":
        return ReplayProvider()
    if mode == "live":
        from .live import LiveProvider
        return LiveProvider()
    raise ValueError(f"unknown data mode '{mode}' (use 'replay' or 'live')")