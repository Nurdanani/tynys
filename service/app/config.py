"""Service settings. Everything can be overridden with environment variables."""
import os
from pathlib import Path

# Project root = the folder that contains data/ and models/ (parent of service/)
PROJECT_DIR = Path(os.getenv("TYNYS_PROJECT_DIR", Path(__file__).resolve().parents[2]))
MODELS_DIR = PROJECT_DIR / "models"
DATA_DIR = PROJECT_DIR / "data"

MODEL_VERSION = os.getenv("TYNYS_MODEL_VERSION", "v2")   # reads models/meta_v2.json etc.
DATA_MODE = os.getenv("TYNYS_DATA_MODE", "replay")        # "replay" now; "live" in stage 2

UTC_OFFSET_HOURS = 5        # Almaty is UTC+5 (same assumption as in notebook 02)
HISTORY_HOURS = 72          # how much PM2.5 history is needed before the forecast time
HORIZON_HOURS = 24

# ---- live mode (stage 2) ----
OPENAQ_BASE = "https://api.openaq.org/v3"
OPENMETEO_FORECAST = "https://api.open-meteo.com/v1/forecast"
ALMATY_LAT, ALMATY_LON = 43.238, 76.945
LIVE_CACHE_MINUTES = int(os.getenv("TYNYS_CACHE_MIN", "30"))   # how often live data is re-downloaded
MIN_STATION_SHARE = 0.6     # forecast origin = newest hour when >= 60% of stations have a value