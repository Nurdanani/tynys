"""Live data: PM2.5 from OpenAQ v3 + weather (past and forecast) from Open-Meteo.
The API key is read from the .env file (OPENAQ_API_KEY) and is never printed or returned."""
import os
import threading
import time
from datetime import datetime, timezone
from typing import Callable, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

from .config import (ALMATY_LAT, ALMATY_LON, DATA_DIR, HISTORY_HOURS, HORIZON_HOURS,
                     LIVE_CACHE_MINUTES, MIN_STATION_SHARE, OPENAQ_BASE, OPENMETEO_FORECAST,
                     PROJECT_DIR)
from .features import WEATHER_COLS


def _utc_now() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc))


class LiveProvider:
    mode = "live"

    def __init__(self, now_fn: Callable[[], pd.Timestamp] = _utc_now, http=requests, sleep=time.sleep):
        load_dotenv(PROJECT_DIR / ".env")
        self._key = os.getenv("OPENAQ_API_KEY")
        self._now, self._http, self._sleep = now_fn, http, sleep
        self._stations = pd.read_csv(DATA_DIR / "interim" / "stations_selected.csv")[
            ["sensor_id", "name", "lat", "lon"]]
        self._pm = pd.DataFrame(columns=["sensor_id", "datetime_utc", "pm25"])
        self._weather = pd.DataFrame(columns=["datetime_utc"] + WEATHER_COLS)
        self._loaded_at: Optional[pd.Timestamp] = None
        self.version = 0
        self.last_error: Optional[str] = None
        self.failed_sensors: list = []
        self._lock = threading.Lock()

    # ---------- downloading ----------
    def _get(self, url, params=None, headers=None, retries=5):
        for attempt in range(1, retries + 1):
            r = self._http.get(url, params=params, headers=headers, timeout=60)
            if r.status_code == 429:
                self._sleep(60)
                continue
            if r.status_code >= 500:
                self._sleep(5 * attempt)
                continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError(f"{url} failed after {retries} retries")

    def _fetch_sensor(self, sensor_id: int, t_from: pd.Timestamp, t_to: pd.Timestamp) -> list:
        data = self._get(f"{OPENAQ_BASE}/sensors/{sensor_id}/hours",
                         params={"datetime_from": t_from.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "datetime_to": t_to.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 1000},
                         headers={"X-API-Key": self._key})
        return [{"sensor_id": sensor_id,
                 "datetime_utc": d["period"]["datetimeFrom"]["utc"],
                 "pm25": d["value"]} for d in data.get("results", [])]

    def _fetch_weather(self) -> pd.DataFrame:
        data = self._get(OPENMETEO_FORECAST, params={
            "latitude": ALMATY_LAT, "longitude": ALMATY_LON,
            "hourly": ",".join(WEATHER_COLS), "timezone": "UTC",
            "past_days": 4, "forecast_days": 3})
        w = pd.DataFrame(data["hourly"]).rename(columns={"time": "datetime_utc"})
        w["datetime_utc"] = pd.to_datetime(w["datetime_utc"], utc=True)
        return w

    def refresh(self):
        """Download the last hours of PM2.5 for all stations and the weather. Safe to call any time."""
        if not self._key:
            raise RuntimeError("OPENAQ_API_KEY not found. Put it into the .env file in the project folder.")
        now = self._now()
        t_from = (now - pd.Timedelta(hours=HISTORY_HOURS + 24)).floor("h")
        t_to = now.ceil("h") + pd.Timedelta(hours=1)
        rows, failed = [], []
        for sid in self._stations["sensor_id"]:
            try:
                rows += self._fetch_sensor(int(sid), t_from, t_to)
            except Exception:
                failed.append(int(sid))
            self._sleep(1.0)                      # stay below the OpenAQ rate limit
        if len(failed) > len(self._stations) * 0.5:
            raise RuntimeError(f"OpenAQ: {len(failed)} of {len(self._stations)} stations failed")
        pm = pd.DataFrame(rows, columns=["sensor_id", "datetime_utc", "pm25"])
        pm["datetime_utc"] = pd.to_datetime(pm["datetime_utc"], utc=True)
        weather = self._fetch_weather()
        with self._lock:
            self._pm, self._weather = pm, weather
            self._loaded_at, self.failed_sensors = now, failed
            self.version += 1
            self.last_error = None

    def ensure_fresh(self):
        age_ok = (self._loaded_at is not None and
                  self._now() - self._loaded_at < pd.Timedelta(minutes=LIVE_CACHE_MINUTES))
        if age_ok:
            return
        try:
            self.refresh()
        except Exception as e:                   # keep serving older data if we have any
            self.last_error = str(e)
            if self._loaded_at is None:
                raise

    # ---------- provider interface ----------
    def stations(self):
        return self._stations

    def pm25(self, t, lookahead: int = 0):
        return self._pm[self._pm["datetime_utc"] <= t]

    def weather(self, t):
        return self._weather[["datetime_utc"] + WEATHER_COLS]

    def latest_time(self) -> pd.Timestamp:
        """Newest hour when at least 60% of the stations have a value (the very last hour is often incomplete),
        limited so that weather exists 24 h later."""
        self.ensure_fresh()
        counts = self._pm.dropna(subset=["pm25"]).groupby("datetime_utc")["sensor_id"].nunique()
        need = MIN_STATION_SHARE * len(self._stations)
        good = counts[counts >= need]
        if good.empty:
            raise RuntimeError("no recent hour with enough stations")
        w_end = self._weather["datetime_utc"].max() - pd.Timedelta(hours=HORIZON_HOURS)
        return min(good.index.max(), w_end)

    def status(self) -> dict:
        return {"loaded_at_utc": self._loaded_at.isoformat() if self._loaded_at is not None else None,
                "failed_sensors": self.failed_sensors, "last_error": self.last_error}