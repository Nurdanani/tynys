"""Live data: PM2.5 from OpenAQ v3 + weather (past and forecast) from Open-Meteo.
The API key is read from the .env file (OPENAQ_API_KEY) and is never printed or returned."""
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Callable, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

from .config import (ALMATY_LAT, ALMATY_LON, DATA_DIR, HISTORY_HOURS, HORIZON_HOURS,
                     LIVE_CACHE_MINUTES, MIN_STATION_SHARE, LIVE_MAX_AGE_HOURS, LIVE_MIN_REPORTING_STATIONS,
                     LIVE_DYNAMIC_STATIONS, LIVE_CATALOG_INTERVAL_HOURS, LIVE_CATALOG_MAX_AGE_HOURS,
                     LIVE_MAX_CANDIDATE_STATIONS, LIVE_MAX_PAGES, LIVE_REQUESTS_PER_MINUTE,
                     LIVE_WORKERS, OPENAQ_BASE, OPENMETEO_FORECAST,
                     PROJECT_DIR)
from .features import WEATHER_COLS
from .station_catalog import ALMATY_BBOX, parse_locations, spatially_balanced_subset


def _utc_now() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc))


def _load_key():
    """OPENAQ_API_KEY from the environment or from .env. Reads .env saved by Windows PowerShell
    (UTF-16) and by Notepad (UTF-8 with BOM), which the usual loaders do not understand."""
    if os.getenv("OPENAQ_API_KEY"):
        return os.getenv("OPENAQ_API_KEY").strip()
    for folder in (PROJECT_DIR, PROJECT_DIR / "service"):
        f = folder / ".env"
        if not f.is_file():
            continue
        raw = f.read_bytes()
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="ignore")
        for line in text.splitlines():
            name, _, value = line.strip().partition("=")
            if name.strip() == "OPENAQ_API_KEY" and value.strip().strip("'\""):
                return value.strip().strip("'\"")
    return None


class LiveProvider:
    mode = "live"

    @property
    def has_key(self) -> bool:
        return bool(self._key)

    def __init__(self, now_fn: Callable[[], pd.Timestamp] = _utc_now, http=requests, sleep=time.sleep):
        self._key = _load_key()
        self._now, self._http, self._sleep = now_fn, http, sleep
        # Optional independently refreshed catalog. Never rewrite the historical
        # training split; this file is produced by tools/discover_live_stations.py.
        station_file = DATA_DIR / "live" / "stations_live.csv"
        if not station_file.exists():
            station_file = DATA_DIR / "interim" / "stations_selected.csv"
        self._catalog = pd.read_csv(station_file)[["sensor_id", "name", "lat", "lon"]]
        self._catalog = self._catalog.drop_duplicates("sensor_id").reset_index(drop=True)
        self._stations = self._catalog.copy()
        self._dynamic = LIVE_DYNAMIC_STATIONS
        self._catalog_checked_at: Optional[pd.Timestamp] = None
        self.catalog_error: Optional[str] = None
        self.catalog_total_eligible = len(self._catalog)
        self.catalog_source = "cached" if station_file.parent.name == "live" else "bootstrap"
        self._rate_lock = threading.Lock()
        self._next_api_request = 0.0
        self._pm = pd.DataFrame(columns=["sensor_id", "datetime_utc", "pm25"])
        self._weather = pd.DataFrame(columns=["datetime_utc"] + WEATHER_COLS)
        self._loaded_at: Optional[pd.Timestamp] = None
        self.version = 0
        self.last_error: Optional[str] = None
        self.failed_sensors: list = []
        self._lock = threading.Lock()
        self._refresh_lock = threading.Lock()
        self.observations_current = 0
        self.sync_expected = 0
        self.sync_completed = 0

    # ---------- downloading and dynamically discovering monitoring stations ----------
    def _limit_api_rate(self):
        """Space API requests globally across the worker threads (default: 45/min)."""
        with self._rate_lock:
            now = time.monotonic()
            delay = max(0.0, self._next_api_request - now)
            if delay:
                self._sleep(delay)
            self._next_api_request = max(time.monotonic(), self._next_api_request) + 60.0 / LIVE_REQUESTS_PER_MINUTE

    def _get(self, url, params=None, headers=None, retries=2):
        for attempt in range(1, retries + 1):
            if url.startswith(OPENAQ_BASE):
                self._limit_api_rate()
            r = self._http.get(url, params=params, headers=headers, timeout=(5, 12))
            if r.status_code in (429, 500, 502, 503, 504):
                if attempt < retries:
                    self._sleep(3 * attempt)
                    continue
                r.raise_for_status()
            if r.status_code in (401, 403):
                # Never include the X-API-Key in an exception message.
                raise RuntimeError("OpenAQ rejected the configured API key (HTTP 401/403)")
            r.raise_for_status()
            return r.json()
        raise RuntimeError("OpenAQ request failed after retries")

    def _discover_catalog(self, now):
        """Query all pages of PM2.5 locations, validate, and atomically cache.

        Called only in the background sync, never in a FastAPI request handler.
        The last known catalog remains available when OpenAQ is unavailable.
        """
        west, south, east, north = ALMATY_BBOX
        locations = []
        for page in range(1, LIVE_MAX_PAGES + 1):
            data = self._get(
                f"{OPENAQ_BASE}/locations",
                params={"bbox": f"{west},{south},{east},{north}", "parameters_id": 2,
                        "limit": 1000, "page": page},
                headers={"X-API-Key": self._key, "User-Agent": "TYNYS research prototype"},
            )
            batch = data.get("results", [])
            locations.extend(batch)
            total = data.get("meta", {}).get("found")
            if not batch or (total is not None and len(locations) >= int(total)) or len(batch) < 1000:
                break
        stations = parse_locations(locations, now=now, max_age_hours=LIVE_CATALOG_MAX_AGE_HOURS)
        if len(stations) < LIVE_MIN_REPORTING_STATIONS:
            raise RuntimeError(f"OpenAQ discovery found {len(stations)} suitable Almaty PM2.5 locations")
        # Guard against unexpected very large datasets / exhausted API quota.
        # Public status reports the cap; it never claims unlimited coverage.
        self.catalog_total_eligible = len(stations)
        stations = spatially_balanced_subset(stations, LIVE_MAX_CANDIDATE_STATIONS)
        cache = DATA_DIR / "live" / "stations_live.csv"
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache.with_suffix(".csv.tmp")
            stations.to_csv(tmp, index=False)
            tmp.replace(cache)
        except OSError:
            # No disk space / OneDrive locked: use the in-memory catalog.
            pass
        return stations

    def _update_catalog(self, now):
        if not self._dynamic:
            return self._catalog.copy()
        if (self._catalog_checked_at is not None and
                now - self._catalog_checked_at < pd.Timedelta(hours=LIVE_CATALOG_INTERVAL_HOURS)):
            return self._catalog.copy()
        self._catalog_checked_at = now
        try:
            catalog = self._discover_catalog(now)
            self._catalog = catalog
            self.catalog_source = "OpenAQ dynamic discovery"
            self.catalog_error = None
        except Exception as exc:
            self.catalog_error = type(exc).__name__ + ": " + str(exc)[:140]
            # If discovery is temporarily down, try the cached catalog;
            # the download/freshness checks must still pass before Live is shown.
        return self._catalog.copy()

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
        """Sync all discoverable PM2.5 stations with bounded parallelism and rate.

        Called by the pre-existing background worker. Active stations are
        determined from actual sensor values (not catalog metadata).
        """
        if not self._key:
            raise RuntimeError("OPENAQ_API_KEY not found. Put it into .env in the project folder.")
        now = self._now()
        candidates = self._update_catalog(now)
        t_from = (now - pd.Timedelta(hours=HISTORY_HOURS + 24)).floor("h")
        t_to = now.ceil("h") + pd.Timedelta(hours=1)
        rows, failed = [], []
        with self._lock:
            self.sync_expected = len(candidates)
            self.sync_completed = 0
        # Keep only a few requests in flight. In particular, an invalid API
        # key must NOT queue hundreds of doomed calls before we fall back.
        iterator = iter(candidates["sensor_id"])
        with ThreadPoolExecutor(max_workers=LIVE_WORKERS) as pool:
            pending = {}

            def submit_next():
                try:
                    sid = int(next(iterator))
                except StopIteration:
                    return
                pending[pool.submit(self._fetch_sensor, sid, t_from, t_to)] = sid

            for _ in range(LIVE_WORKERS):
                submit_next()
            while pending:
                future = next(as_completed(tuple(pending)))
                sid = pending.pop(future)
                try:
                    rows.extend(future.result())
                except Exception as exc:
                    if "API key" in str(exc) or "HTTP 401/403" in str(exc):
                        raise RuntimeError("OpenAQ denied access: verify your API key") from exc
                    failed.append(sid)
                finally:
                    with self._lock:
                        self.sync_completed += 1
                submit_next()
        pm = pd.DataFrame(rows, columns=["sensor_id", "datetime_utc", "pm25"])
        if pm.empty:
            raise RuntimeError("OpenAQ returned no PM2.5 readings for available stations")
        pm["datetime_utc"] = pd.to_datetime(pm["datetime_utc"], utc=True, errors="coerce")
        pm["pm25"] = pd.to_numeric(pm["pm25"], errors="coerce")
        pm = pm.dropna(subset=["datetime_utc", "pm25"])
        pm = pm[pm["pm25"].between(0, 1000)]
        pm = pm.drop_duplicates(["sensor_id", "datetime_utc"], keep="last")
        newest = pm["datetime_utc"].max()
        if pd.isna(newest) or (now - newest).total_seconds() / 3600 > LIVE_MAX_AGE_HOURS:
            raise RuntimeError(f"OpenAQ has no sufficiently recent PM2.5 data (newest: {newest})")
        current = pm[pm["datetime_utc"] >= now - pd.Timedelta(hours=LIVE_MAX_AGE_HOURS)]
        active_ids = set(current["sensor_id"].unique())
        if len(active_ids) < LIVE_MIN_REPORTING_STATIONS:
            raise RuntimeError(f"Only {len(active_ids)} stations have recent measurements; need {LIVE_MIN_REPORTING_STATIONS}")
        weather = self._fetch_weather()
        # Exclude disconnected sensors from Live rendering and from the
        # synchronization percentage used to select a forecast origin.
        active_stations = candidates[candidates["sensor_id"].isin(active_ids)].copy()
        active_pm = pm[pm["sensor_id"].isin(active_ids)].copy()
        with self._lock:
            self._stations = active_stations
            self._pm, self._weather = active_pm, weather
            self._loaded_at, self.failed_sensors = now, failed
            self.observations_current = len(active_ids)
            self.version += 1
            self.last_error = None

    def ensure_fresh(self):
        age_ok = (self._loaded_at is not None and
                  self._now() - self._loaded_at < pd.Timedelta(minutes=LIVE_CACHE_MINUTES))
        if age_ok:
            return
        with self._refresh_lock:
            # Another request or the background job may have refreshed while waiting.
            if self._loaded_at is not None and self._now() - self._loaded_at < pd.Timedelta(minutes=LIVE_CACHE_MINUTES):
                return
            try:
                self.refresh()
            except Exception as e:  # last successful readings remain, but are explicitly marked as stale
                self.last_error = type(e).__name__ + ": " + str(e)[:180]
                if self._loaded_at is None:
                    raise

    # ---------- provider interface ----------
    def stations(self):
        return self._stations

    def pm25(self, t, lookahead: int = 0):
        return self._pm[self._pm["datetime_utc"] <= t]

    def weather(self, t):
        return self._weather[["datetime_utc"] + WEATHER_COLS]

    def latest_time(self, refresh: bool = True) -> pd.Timestamp:
        """Newest hour when at least 60% of the stations have a value (the very last hour is often incomplete),
        limited so that weather exists 24 h later."""
        if refresh:
            self.ensure_fresh()
        if self._loaded_at is None:
            raise RuntimeError("Live measurements are still syncing")
        counts = self._pm.dropna(subset=["pm25"]).groupby("datetime_utc")["sensor_id"].nunique()
        # Historical catalog may include disconnected sensors. Measure coverage among
        # sensors that actually reported in the freshness window, not every old ID.
        fresh_cutoff = self._now() - pd.Timedelta(hours=LIVE_MAX_AGE_HOURS)
        fresh = self._pm[self._pm["datetime_utc"] >= fresh_cutoff]["sensor_id"].nunique()
        need = max(LIVE_MIN_REPORTING_STATIONS, int(fresh * MIN_STATION_SHARE + 0.9999))
        good = counts[(counts >= need) & (counts.index >= fresh_cutoff)]
        if good.empty:
            raise RuntimeError("not enough synchronized recent stations for a live forecast")
        w_end = self._weather["datetime_utc"].max() - pd.Timedelta(hours=HORIZON_HOURS)
        latest = min(good.index.max(), w_end)
        if (self._now() - latest).total_seconds() / 3600 > LIVE_MAX_AGE_HOURS:
            raise RuntimeError("latest model-usable live observation is stale")
        return latest

    def status(self) -> dict:
        return {"loaded_at_utc": self._loaded_at.isoformat() if self._loaded_at is not None else None,
                "failed_sensors": self.failed_sensors[:10], "failed_sensors_count": len(self.failed_sensors),
                "reporting_stations": self.observations_current,
                "configured_stations": len(self._stations), "catalog_candidates": len(self._catalog),
                "catalog_source": self.catalog_source, "dynamic_discovery": self._dynamic,
                "catalog_total_eligible": self.catalog_total_eligible,
                "catalog_truncated": self.catalog_total_eligible > len(self._catalog),
                "catalog_last_checked_utc": (self._catalog_checked_at.isoformat()
                                             if self._catalog_checked_at is not None else None),
                "catalog_error": self.catalog_error,
                "sync_expected": self.sync_expected, "sync_completed": self.sync_completed,
                "last_error": self.last_error}