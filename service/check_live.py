"""Run this once on your computer to check the live connection:   py check_live.py
It never prints your API key."""
import os
import sys
import time

import pandas as pd
import requests
from dotenv import load_dotenv

from app.config import OPENAQ_BASE, OPENMETEO_FORECAST, PROJECT_DIR, ALMATY_LAT, ALMATY_LON
from app.features import WEATHER_COLS

load_dotenv(PROJECT_DIR / ".env")
key = os.getenv("OPENAQ_API_KEY")
print("1) .env file:", (PROJECT_DIR / ".env"), "| exists:", (PROJECT_DIR / ".env").exists())
print("   API key found:", bool(key))
if not key:
    sys.exit("Put OPENAQ_API_KEY=... into the .env file in the project folder and run again.")

st = pd.read_csv(PROJECT_DIR / "data" / "interim" / "stations_selected.csv")
sid = int(st["sensor_id"].iloc[0])
now = pd.Timestamp.now(tz="UTC")
r = requests.get(f"{OPENAQ_BASE}/sensors/{sid}/hours", headers={"X-API-Key": key}, timeout=60, params={
    "datetime_from": (now - pd.Timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "datetime_to": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 1000})
print("2) OpenAQ status:", r.status_code, "(200 = key works, 401 = key is wrong)")
res = r.json().get("results", []) if r.ok else []
print("   records for the last 48 h from one station:", len(res))
if res:
    print("   newest record:", res[-1]["period"]["datetimeFrom"]["utc"], "| PM2.5 =", res[-1]["value"])

w = requests.get(OPENMETEO_FORECAST, timeout=60, params={
    "latitude": ALMATY_LAT, "longitude": ALMATY_LON, "hourly": ",".join(WEATHER_COLS),
    "timezone": "UTC", "past_days": 4, "forecast_days": 3})
print("3) Open-Meteo status:", w.status_code)
if w.ok:
    h = w.json()["hourly"]
    print("   weather hours:", len(h["time"]), "| from", h["time"][0], "to", h["time"][-1])

print("4) Full download for all 45 stations (about 1 minute)...")
from app.live import LiveProvider
t0 = time.time()
p = LiveProvider()
p.refresh()
print("   done in", round(time.time() - t0), "s | failed stations:", len(p.failed_sensors))
t = p.latest_time()
print("   newest usable hour (UTC):", t, "| age:", round((now - t).total_seconds() / 3600, 1), "h")
print("OK. Now start the service with live data:")
print("   Windows PowerShell:  $env:TYNYS_DATA_MODE='live'; py -m uvicorn app.main:app --reload")