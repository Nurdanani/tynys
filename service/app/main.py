"""Tynys API: station-level 24 h PM2.5 forecast.
Run:  uvicorn app.main:app --reload     (from the service/ folder)
Docs: http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, model_validator

from .config import DATA_MODE, HORIZON_HOURS, UTC_OFFSET_HOURS
from .features import build_features
from .model import ModelBundle
from .providers import get_provider
from .risk import Profile, RiskResult, assess
state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = ModelBundle()
    state["provider"] = get_provider(DATA_MODE)
    if state["provider"].mode == "live":
        try:
            state["provider"].ensure_fresh()      # download once at start (about a minute)
        except Exception as e:
            print("WARNING: first live download failed:", e)
    yield
    state.clear()


app = FastAPI(title="Tynys: Almaty PM2.5 forecast", version="0.2.0", lifespan=lifespan)


# ---------- schemas ----------
class StationForecast(BaseModel):
    sensor_id: int
    name: str
    lat: float
    lon: float
    pm25_now: float
    pm25_forecast: float = Field(description="PM2.5 in ug/m3, 24 h ahead")
    category: str = Field(description="AQI category from the classifier")
    category_from_pm25: str = Field(description="AQI category from the regression value")
    probabilities: dict[str, float]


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


# ---------- logic ----------
def _origin(as_of: Optional[str]) -> pd.Timestamp:
    provider = state["provider"]
    try:
        latest = provider.latest_time()
    except Exception as e:
        raise HTTPException(503, f"live data is not available right now: {e}")
    if as_of is None:
        return latest
    if provider.mode == "live":
        raise HTTPException(422, "as_of can only be used in replay mode; live mode always uses the newest data")
    try:
        t = pd.Timestamp(as_of)
    except Exception:
        raise HTTPException(422, "as_of is not a valid date-time")
    t = (t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")).floor("h")
    if t > latest:
        raise HTTPException(422, f"as_of is later than the newest available time ({latest.isoformat()})")
    return t


@lru_cache(maxsize=32)
def _forecast_cached(t: pd.Timestamp, version: int) -> ForecastResponse:
    provider, model = state["provider"], state["model"]
    stations = provider.stations()
    X = build_features(provider.pm25(t), provider.weather(t), stations, t, model.features)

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
        rows.append(StationForecast(
            sensor_id=int(sid), name=info.loc[sid, "name"],
            lat=float(info.loc[sid, "lat"]), lon=float(info.loc[sid, "lon"]),
            pm25_now=round(float(X.loc[sid, "pm25"]), 1), pm25_forecast=round(float(r["pm25_pred"]), 1),
            category=r["category_classifier"], category_from_pm25=r["category_regression"],
            probabilities={c: round(float(r[f"p_{i}"]), 3) for i, c in enumerate(model.classes)}))
    target = t + pd.Timedelta(hours=HORIZON_HOURS)
    return ForecastResponse(
        made_at_utc=t.isoformat(), forecast_for_utc=target.isoformat(),
        forecast_for_local=(target + pd.Timedelta(hours=UTC_OFFSET_HOURS)).strftime("%Y-%m-%d %H:%M (UTC+5)"),
        model_version=model.version, stations=rows, skipped_stations=skipped)


def _nearest(stations: list[StationForecast], lat: float, lon: float) -> StationForecast:
    k = np.cos(np.radians(lat))
    d = [((s.lat - lat) ** 2 + ((s.lon - lon) * k) ** 2) for s in stations]
    return stations[int(np.argmin(d))]


def _forecast_at(t: pd.Timestamp) -> ForecastResponse:
    return _forecast_cached(t, state["provider"].version)


# ---------- endpoints ----------
@app.get("/health")
def health():
    p = state["provider"]
    out = {"status": "ok", "data_mode": p.mode, "model_version": state["model"].version}
    try:
        t = p.latest_time()
        out["newest_forecast_time_utc"] = t.isoformat()
        out["data_age_hours"] = round((pd.Timestamp.now(tz="UTC") - t).total_seconds() / 3600, 1)
    except Exception as e:
        out["status"] = "degraded"
        out["problem"] = str(e)
    if hasattr(p, "status"):
        out["live"] = p.status()
    return out


@app.get("/stations")
def stations():
    return state["provider"].stations().to_dict(orient="records")


@app.get("/forecast", response_model=ForecastResponse)
def forecast(as_of: Optional[str] = Query(None, description="UTC time; default: latest")):
    """Forecast for all stations (data for the map)."""
    return _forecast_at(_origin(as_of))


@app.post("/predict", response_model=StationForecast)
def predict(req: PredictRequest):
    """Forecast for one station, or for the station nearest to (lat, lon)."""
    res = _forecast_at(_origin(req.as_of))
    if req.sensor_id is not None:
        for s in res.stations:
            if s.sensor_id == req.sensor_id:
                return s
        raise HTTPException(404, res.skipped_stations.get(req.sensor_id, "unknown station"))
    return _nearest(res.stations, req.lat, req.lon)



# ---------- risk (stage 3) ----------
class RiskRequest(PredictRequest):
    profile: Profile


class RiskResponse(BaseModel):
    forecast_for_local: str
    station: StationForecast
    risk: RiskResult


@app.post("/risk", response_model=RiskResponse)
def risk(req: RiskRequest):
    """Personal risk for the chosen station or the station nearest to (lat, lon)."""
    res = _forecast_at(_origin(req.as_of))
    station = predict(req)
    return RiskResponse(forecast_for_local=res.forecast_for_local, station=station,
                        risk=assess(station.pm25_forecast, req.profile))


@app.post("/risk/map")
def risk_map(profile: Profile):
    """Personal risk at every station (data for the map)."""
    res = _forecast_at(_origin(None))
    points = []
    for s in res.stations:
        r = assess(s.pm25_forecast, profile)
        points.append({"sensor_id": s.sensor_id, "name": s.name, "lat": s.lat, "lon": s.lon,
                       "pm25_forecast": s.pm25_forecast, "score": r.score, "level": r.level})
    return {"forecast_for_local": res.forecast_for_local, "stations": points}



# ---------- map page ----------
from pathlib import Path
from fastapi.responses import FileResponse


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "map.html")