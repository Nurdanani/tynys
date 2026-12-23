"""Checks OpenAQ credentials and weather service without printing the key.
Run from project root: python service/check_live.py
"""
import requests
from app.config import OPENAQ_BASE, OPENMETEO_FORECAST, DATA_DIR
from app.live import _load_key
import pandas as pd

def main():
    key=_load_key()
    print("OpenAQ key found:", bool(key))
    if not key:
        print("No key found. Copy .env.example to .env and fill OPENAQ_API_KEY in project root.")
        return 1
    sid=int(pd.read_csv(DATA_DIR/'interim'/'stations_selected.csv')['sensor_id'].iloc[0])
    try:
        r=requests.get(f"{OPENAQ_BASE}/sensors/{sid}/hours",headers={"X-API-Key":key},params={"limit":1},timeout=25)
        print("OpenAQ HTTP status:",r.status_code)
        if r.status_code==401:print("Invalid/expired key; check your OpenAQ Explorer account.")
        if r.status_code==429:print("OpenAQ rate limit reached; retry later.")
    except requests.RequestException as e:
        print("OpenAQ connection failed:",type(e).__name__)
        return 2
    try:
        w=requests.get(OPENMETEO_FORECAST,params={"latitude":43.238,"longitude":76.945,"hourly":"temperature_2m","forecast_days":1},timeout=25)
        print("Open-Meteo HTTP status:",w.status_code)
    except requests.RequestException as e:
        print("Open-Meteo connection failed:",type(e).__name__)
    return 0 if r.status_code==200 else 1

if __name__=="__main__":
    raise SystemExit(main())
