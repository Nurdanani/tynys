"""Tynys API: station-level 24 h PM2.5 forecast, personal risk, advice and wellbeing support
in English (en), Russian (ru) and Kazakh (kk).

Run:  uvicorn app.main:app --reload     (from the service/ folder)
Docs: http://127.0.0.1:8000/docs
"""
import asyncio
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator

from .aqi import category_id, category_index, base_score
from .config import (DATA_MODE, DEFAULT_LANG, HORIZON_HOURS, LANGS, UTC_OFFSET_HOURS,
                     LIVE_CACHE_MINUTES, LIVE_MAX_AGE_HOURS, MODELS_DIR)
from .features import build_features
from .geocode import search as geocode_search
from .i18n import t, ui_strings
from .model import ModelBundle
from .providers import get_provider
from .render import compare_payload, risk_payload
from .risk import Profile, assess

state = {}


def _validate_live_forecast(provider, model):
    """Never present Live until the selected sensors can produce a real model forecast.

    A successful HTTP response alone does not guarantee enough synchronized history
    for the model. Run this check off the event loop before switching the provider.
    """
    ts = provider.latest_time(refresh=False)
    stations = provider.stations()
    x = build_features(provider.pm25(ts), provider.weather(ts), stations, ts, model.features)
    good = x.notna().all(axis=1)
    if not good.any():
        raise RuntimeError("OpenAQ data downloaded, but no station has sufficient features for a forecast")
    prediction = model.predict(x[good])
    if prediction.empty or not np.isfinite(prediction["pm25_pred"].to_numpy(dtype=float)).all():
        raise RuntimeError("The live model returned no valid PM2.5 predictions")


def _switch_provider(provider, fallback_reason=None, live_error=None):
    """Activate one consistent data source, with a visible provenance marker."""
    changed = state.get("provider") is not provider
    provider.fallback_reason = fallback_reason
    if provider.mode == "replay":
        provider.last_error = live_error
    state["provider"] = provider
    if changed:
        _forecast_cached.cache_clear()


async def _sync_live_once(live, archive) -> bool:
    """One nonblocking OpenAQ sync attempt, with honest historical fallback."""
    try:
        await asyncio.to_thread(live.ensure_fresh)
        # The LiveProvider deliberately preserves last successful data on errors.
        # This is not evidence of a successful fresh sync, so use the archive.
        if live.last_error:
            raise RuntimeError(live.last_error)
        await asyncio.to_thread(_validate_live_forecast, live, state["model"])
        from .monitor import verify_observed
        try:
            await asyncio.to_thread(verify_observed, live._pm)
        except OSError as exc:
            print("WARNING: Live validation log could not be saved:", type(exc).__name__)
        _switch_provider(live)
        return True
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        detail = type(exc).__name__ + ": " + str(exc)[:170]
        print("WARNING: OpenAQ unavailable; using historical demonstration:", detail)
        _switch_provider(archive, fallback_reason="live_unavailable", live_error=detail)
        return False


async def _live_refresh_worker():
    """Keep trying Live in the background; archived forecasts remain available."""
    live = state.get("live_provider")
    archive = state.get("archive_provider")
    if live is None or archive is None:
        return
    while True:
        success = await _sync_live_once(live, archive)
        retry = LIVE_CACHE_MINUTES if success else min(5, LIVE_CACHE_MINUTES)
        await asyncio.sleep(max(60, retry * 60))


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = ModelBundle()
    provider = get_provider(DATA_MODE)
    updater = None
    if provider.mode == "live":
        # Never wait for dozens of external calls before the page can be used.
        # Start with a working historical forecast, then switch once Live is valid.
        from .providers import ReplayProvider
        archive = ReplayProvider()
        state["live_provider"] = provider
        state["archive_provider"] = archive
        _switch_provider(archive, fallback_reason="syncing")
        updater = asyncio.create_task(_live_refresh_worker())
    else:
        state["provider"] = provider
    try:
        yield
    finally:
        if updater is not None:
            updater.cancel()
            try:
                await updater
            except asyncio.CancelledError:
                pass
        _forecast_cached.cache_clear()
        state.clear()


app = FastAPI(title="Tynys: Almaty PM2.5 forecast and personal risk", version="1.0.0", lifespan=lifespan)


# Website static files, preserving the existing API.
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
# ---------- schemas ----------
class StationForecast(BaseModel):
    sensor_id: int
    name: str
    lat: float
    lon: float
    pm25_now: float
    pm25_forecast: float = Field(description="PM2.5 in ug/m3, 24 h ahead")
    category: str = Field(description="AQI category id from the forecast PM2.5 (current EPA limits)")
    category_name: str = Field("", description="category name in the requested language")
    category_index: int
    base_score: float = Field(description="1-100 score for a healthy adult")


class ForecastResponse(BaseModel):
    made_at_utc: str
    forecast_for_utc: str
    forecast_for_local: str
    model_version: str
    stations: list[StationForecast]
    skipped_stations: dict[int, str] = Field(description="stations without enough recent data")


class PredictRequest(BaseModel):
    sensor_id: Optional[int] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    as_of: Optional[str] = Field(None, description="UTC time, e.g. 2026-11-20T10:00. Default: latest")

    @model_validator(mode="after")
    def need_place(self):
        if self.sensor_id is None and (self.lat is None or self.lon is None):
            raise ValueError("give sensor_id or both lat and lon")
        return self


class ProfileIn(BaseModel):
    age: int = Field(..., ge=0, le=120)
    pregnant: bool = False
    heart_disease: bool = False
    lung_disease: bool = False
    diabetes: bool = False
    allergies: bool = False
    recent_surgery: bool = False
    takes_medication: bool = False
    outdoor_activity: bool = False
    with_children: bool = False
    feeling: Optional[Literal["fine", "worried", "stressed"]] = None


class RiskRequest(PredictRequest):
    profile: ProfileIn


# ---------- helpers ----------
def _lang(lang: str) -> str:
    if lang not in LANGS:
        raise HTTPException(422, f"lang must be one of {list(LANGS)}")
    return lang


def _profile(p: ProfileIn) -> Profile:
    return Profile(**p.model_dump())


def _origin(as_of: Optional[str]) -> pd.Timestamp:
    provider = state["provider"]
    try:
        if provider.mode == "live":
            if provider._loaded_at is None:
                raise HTTPException(503, "Live measurements are syncing; please retry shortly")
            latest = provider.latest_time(refresh=False)
        else:
            latest = provider.latest_time()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(503, f"live data is not available right now: {e}")
    if as_of is None:
        return latest
    if provider.mode == "live":
        raise HTTPException(422, "as_of can only be used in replay mode; live mode always uses the newest data")
    try:
        ts = pd.Timestamp(as_of)
    except Exception:
        raise HTTPException(422, "as_of is not a valid date-time")
    ts = (ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")).floor("h")
    if ts > latest:
        raise HTTPException(422, f"as_of is later than the newest available time ({latest.isoformat()})")
    return ts


@lru_cache(maxsize=32)
def _forecast_cached(ts: pd.Timestamp, version: int) -> ForecastResponse:
    provider, model = state["provider"], state["model"]
    stations = provider.stations()
    X = build_features(provider.pm25(ts), provider.weather(ts), stations, ts, model.features)

    skipped, ok = {}, X.notna().all(axis=1)
    for sid in X.index[~ok]:
        skipped[int(sid)] = "not enough recent PM2.5 history"
    for sid in set(stations["sensor_id"]) - set(X.index):
        skipped[int(sid)] = "no data"
    if ok.sum() == 0:
        raise HTTPException(503, "no station has enough recent data for this time")

    pred = model.predict(X[ok])
    info = stations.set_index("sensor_id")
    rows = []
    for sid, r in pred.iterrows():
        pm = float(r["pm25_pred"])
        rows.append(StationForecast(
            sensor_id=int(sid), name=info.loc[sid, "name"],
            lat=float(info.loc[sid, "lat"]), lon=float(info.loc[sid, "lon"]),
            pm25_now=round(float(X.loc[sid, "pm25"]), 1), pm25_forecast=round(pm, 1),
            category=category_id(pm), category_index=category_index(pm), base_score=round(base_score(pm), 1)))
    target = ts + pd.Timedelta(hours=HORIZON_HOURS)
    if provider.mode == "live":
        try:
            from .monitor import log_forecasts, verify_observed
            log_forecasts(ts, target, rows)
            verify_observed(provider._pm)
        except OSError as e:
            print("WARNING: live validation storage unavailable:", type(e).__name__)
    return ForecastResponse(
        made_at_utc=ts.isoformat(), forecast_for_utc=target.isoformat(),
        forecast_for_local=(target + pd.Timedelta(hours=UTC_OFFSET_HOURS)).strftime("%Y-%m-%d %H:%M (UTC+5)"),
        model_version=model.version, stations=rows, skipped_stations=skipped)


def _forecast_at(ts: pd.Timestamp) -> ForecastResponse:
    return _forecast_cached(ts, state["provider"].version)


def _named(s: StationForecast, lang: str) -> StationForecast:
    """Copy of a cached station forecast with the category name in the user's language."""
    return s.model_copy(update={"category_name": t(f"cat.{s.category}", lang)})


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    a = np.radians([lat1, lon1, lat2, lon2])
    h = np.sin((a[2] - a[0]) / 2) ** 2 + np.cos(a[0]) * np.cos(a[2]) * np.sin((a[3] - a[1]) / 2) ** 2
    return float(6371.0 * 2 * np.arcsin(np.sqrt(h)))


def _pick(res: ForecastResponse, req: PredictRequest):
    """The station for the request and the distance to it in km (None when the station was chosen by id)."""
    if req.sensor_id is not None:
        for s in res.stations:
            if s.sensor_id == req.sensor_id:
                return s, None
        raise HTTPException(404, res.skipped_stations.get(req.sensor_id, "unknown station"))
    dists = [_distance_km(req.lat, req.lon, s.lat, s.lon) for s in res.stations]
    i = int(np.argmin(dists))
    return res.stations[i], round(dists[i], 2)


# ---------- endpoints ----------
@app.get("/health")
def health():
    p = state["provider"]
    out = {"status": "ok", "data_mode": p.mode, "model_version": state["model"].version,
           "languages": list(LANGS), "data_source": "OpenAQ" if p.mode == "live" else "Historical CSV",
           "weather_source": "Open-Meteo" if p.mode == "live" else "Historical CSV",
           "refresh_minutes": LIVE_CACHE_MINUTES, "max_observation_age_hours": LIVE_MAX_AGE_HOURS}
    try:
        if p.mode == "live" and p._loaded_at is None:
            # The first network sync is running in the background. Never make
            # /health trigger a blocking OpenAQ request.
            out["status"] = "degraded" if p.last_error else "loading"
            out["problem"] = p.last_error or "Connecting to OpenAQ and syncing stations"
            out["newest_forecast_time_utc"] = None
            out["data_age_hours"] = None
        else:
            newest = p.latest_time(refresh=False) if p.mode == "live" else p.latest_time()
            out["newest_forecast_time_utc"] = newest.isoformat()
            out["data_age_hours"] = round((pd.Timestamp.now(tz="UTC") - newest).total_seconds() / 3600, 1)
            if p.mode == "live" and out["data_age_hours"] > LIVE_MAX_AGE_HOURS:
                out["status"] = "degraded"
                out["problem"] = "Latest observation is stale"
    except Exception as e:
        out["status"] = "degraded"
        out["problem"] = str(e)
    if getattr(p, "fallback_reason", None):
        out["fallback"] = p.fallback_reason
    if getattr(p, "last_error", None):
        out["live_error"] = p.last_error
    out["data_note"] = ("Historical demonstration with archived weather; NOT today's readings or a forecast for tomorrow"
                        if p.mode == "replay" else
                        "OpenAQ latest available observations; forecast model is experimental")
    # Report background catalog progress even when the visible data is the
    # working archive. This helps diagnose why Live is not yet available.
    live_details = state.get("live_provider") if p.mode == "replay" else p
    if live_details is not None and hasattr(live_details, "status"):
        out["live"] = live_details.status()
        if p.mode == "live" and out["live"].get("last_error"):
            out["status"] = "degraded"
    return out


@app.get("/i18n/{lang}")
def i18n(lang: str):
    """Interface texts of the web page in one language."""
    return ui_strings(_lang(lang))


@app.get("/geocode")
def geocode(q: str = Query(..., min_length=3, max_length=120), lang: str = Query(DEFAULT_LANG)):
    """Address search (Almaty area) for the map: [{name, lat, lon}]."""
    try:
        hits = geocode_search(q, _lang(lang))
        st = _forecast_at(_origin(None)).stations if hits else []
        if st:
            for h in hits:
                distances = [(_distance_km(h["lat"], h["lon"], row.lat, row.lon), row)
                             for row in st]
                dist, nearest_row = min(distances, key=lambda pair: pair[0])
                h["nearest_station"] = {"sensor_id": int(nearest_row.sensor_id),
                                        "name": str(nearest_row.name), "distance_km": round(dist, 2)}
        return {"results": hits}
    except Exception:
        raise HTTPException(status_code=503, detail="address search is not available right now")


@app.get("/stations")
def stations():
    return state["provider"].stations().to_dict(orient="records")


@app.get("/nearest")
def nearest(lat: float = Query(..., ge=-90, le=90),
            lon: float = Query(..., ge=-180, le=180)):
    """Grounded haversine distance to the nearest monitored station (not address interpolation)."""
    available = _forecast_at(_origin(None)).stations
    if not available:
        raise HTTPException(503, "station information unavailable")
    rows = []
    for s in available:
        rows.append({"sensor_id": int(s.sensor_id), "name": str(s.name),
                     "lat": float(s.lat), "lon": float(s.lon),
                     "distance_km": round(_distance_km(lat, lon, float(s.lat), float(s.lon)), 2)})
    rows.sort(key=lambda r: r["distance_km"])
    return {"point": {"lat": lat, "lon": lon}, "nearest": rows[0], "alternatives": rows[:3],
            "coverage_warning": rows[0]["distance_km"] > 8}



@app.get("/forecast", response_model=ForecastResponse)
def forecast(as_of: Optional[str] = Query(None, description="UTC time; default: latest"),
             lang: str = Query(DEFAULT_LANG, description="en, ru or kk")):
    """Forecast for all stations (data for the map)."""
    lang = _lang(lang)
    res = _forecast_at(_origin(as_of))
    return res.model_copy(update={"stations": [_named(s, lang) for s in res.stations]})


@app.post("/predict", response_model=StationForecast)
def predict(req: PredictRequest, lang: str = Query(DEFAULT_LANG, description="en, ru or kk")):
    """Forecast for one station, or for the station nearest to (lat, lon)."""
    lang = _lang(lang)
    res = _forecast_at(_origin(req.as_of))
    return _named(_pick(res, req)[0], lang)


@app.post("/risk")
def risk(req: RiskRequest, lang: str = Query(DEFAULT_LANG, description="en, ru or kk")):
    """Personal risk, advice and wellbeing support for the chosen station or the one nearest to (lat, lon)."""
    lang = _lang(lang)
    res = _forecast_at(_origin(req.as_of))
    station, dist = _pick(res, req)
    return {
        "forecast_for_local": res.forecast_for_local,
        "station": {**_named(station, lang).model_dump(), "distance_km": dist},
        "risk": risk_payload(station.pm25_forecast, _profile(req.profile), lang),
    }


@app.post("/risk/compare")
def risk_compare(req: PredictRequest, lang: str = Query(DEFAULT_LANG, description="en, ru or kk")):
    """The same forecast for five example people (screen 'One air, different people')."""
    lang = _lang(lang)
    res = _forecast_at(_origin(req.as_of))
    station, dist = _pick(res, req)
    return {
        "forecast_for_local": res.forecast_for_local,
        "station": {**_named(station, lang).model_dump(), "distance_km": dist},
        "people": compare_payload(station.pm25_forecast, lang),
    }


@app.post("/risk/map")
def risk_map(profile: ProfileIn, lang: str = Query(DEFAULT_LANG, description="en, ru or kk")):
    """Personal risk at every station (data for the map)."""
    lang = _lang(lang)
    res = _forecast_at(_origin(None))
    person = _profile(profile)
    points = []
    for s in res.stations:
        core = assess(s.pm25_forecast, person)
        points.append({"sensor_id": s.sensor_id, "name": s.name, "lat": s.lat, "lon": s.lon,
                       "pm25_forecast": s.pm25_forecast, "score": core.score, "level": core.level,
                       "level_name": t(f"level.{core.level}", lang)})
    return {"forecast_for_local": res.forecast_for_local, "stations": points}


@app.get("/model/live-validation")
def live_validation():
    """Accumulated out-of-sample verification, if live forecasts have matured."""
    from .monitor import quality
    return quality()


@app.get("/model/quality")
def model_quality():
    """Historical held-out metrics, NOT measurements of live forecasting accuracy."""
    path = MODELS_DIR / "metrics_regression_v2.csv"
    if not path.exists():
        raise HTTPException(503, "offline validation metrics are not bundled")
    df = pd.read_csv(path).rename(columns={"Unnamed: 0": "model"})
    if "model" not in df.columns:
        df = df.rename(columns={df.columns[0]: "model"})
    rows = df.to_dict("records")
    best = next((r for r in rows if r["model"] == "XGBoost"), None)
    baseline = next((r for r in rows if "persistence" in r["model"].lower()), None)
    reduction = round(100 * (baseline["MAE"] - best["MAE"]) / baseline["MAE"], 1) if best and baseline else None
    return {"evaluation": "held-out historical split", "metrics": rows,
            "mae_improvement_vs_persistence_percent": reduction,
            "warning": "Live forecasting accuracy is NOT yet validated. Historical evaluation used observed future weather, whereas live inference uses weather forecasts."}


@app.get("/history")
def station_history(sensor_id: int = Query(...), hours: int = Query(24, ge=6, le=72)):
    """Actual past station observations, followed by only ONE predicted point at +24 h."""
    ts = _origin(None)
    res = _forecast_at(ts)
    station = next((s for s in res.stations if s.sensor_id == sensor_id), None)
    if station is None:
        raise HTTPException(404, "station has no usable forecast")
    pm = state["provider"].pm25(ts)
    pm = pm[(pm["sensor_id"] == sensor_id) &
            (pm["datetime_utc"] >= ts - pd.Timedelta(hours=hours)) &
            (pm["datetime_utc"] <= ts)].copy()
    if not pm.empty:
        pm["datetime_utc"] = pd.to_datetime(pm["datetime_utc"], utc=True)
        pm = pm.groupby("datetime_utc", as_index=False)["pm25"].mean().sort_values("datetime_utc")
    observed = [{"time_utc": row["datetime_utc"].isoformat(), "pm25": round(float(row["pm25"]), 1)}
                for _, row in pm.iterrows() if pd.notna(row["pm25"])]
    return {"sensor_id": sensor_id, "source": "OpenAQ" if state["provider"].mode == "live" else "Historical CSV",
            "mode": state["provider"].mode, "observed": observed,
            "forecast": {"time_utc": res.forecast_for_utc, "pm25": station.pm25_forecast},
            "note": "Observed series ends at model origin; only +24h is predicted. No hourly forecast is implied."}


@app.get("/forecast/explain")
def forecast_explain(sensor_id: int = Query(...)):
    ts = _origin(None)
    res = _forecast_at(ts)
    station = next((s for s in res.stations if s.sensor_id == sensor_id), None)
    if station is None:
        raise HTTPException(404, "station has no usable forecast")
    p, model = state["provider"], state["model"]
    X = build_features(p.pm25(ts), p.weather(ts), p.stations(), ts, model.features)
    explanation = model.explain(X.loc[[sensor_id]])
    return {"sensor_id": sensor_id, "forecast_24h": station.pm25_forecast, **explanation}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "index.html")


@app.get("/app", include_in_schema=False)
def interactive_map():
    return FileResponse(Path(__file__).parent / "map.html")
