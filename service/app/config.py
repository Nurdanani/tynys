"""Service settings. Everything can be overridden with environment variables."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root = the folder that contains data/ and models/ (parent of service/)
PROJECT_DIR = Path(os.getenv("TYNYS_PROJECT_DIR", Path(__file__).resolve().parents[2]))
# uvicorn does not read .env automatically. Load project settings BEFORE reading DATA_MODE.
load_dotenv(PROJECT_DIR / ".env", override=False, encoding="utf-8-sig")
MODELS_DIR = PROJECT_DIR / "models"
DATA_DIR = PROJECT_DIR / "data"

MODEL_VERSION = os.getenv("TYNYS_MODEL_VERSION", "v2")   # reads models/meta_v2.json etc.
DATA_MODE = os.getenv("TYNYS_DATA_MODE", "replay")        # "replay" (CSV files) or "live" (OpenAQ + Open-Meteo)

LANGS = ("en", "ru", "kk")
DEFAULT_LANG = "en"

UTC_OFFSET_HOURS = 5        # Almaty is UTC+5 (same assumption as in notebook 02)
HISTORY_HOURS = 72          # how much PM2.5 history is needed before the forecast time
HORIZON_HOURS = 24

# ---- live mode ----
OPENAQ_BASE = "https://api.openaq.org/v3"
OPENMETEO_FORECAST = "https://api.open-meteo.com/v1/forecast"
ALMATY_LAT, ALMATY_LON = 43.238, 76.945
LIVE_CACHE_MINUTES = int(os.getenv("TYNYS_CACHE_MIN", "30"))
LIVE_MAX_AGE_HOURS = int(os.getenv("TYNYS_MAX_OBSERVATION_AGE_HOURS", "8"))
LIVE_MIN_REPORTING_STATIONS = int(os.getenv("TYNYS_MIN_REPORTING_STATIONS", "3"))   # how often live data is re-downloaded
MIN_STATION_SHARE = 0.6     # forecast origin = newest hour when >= 60% of stations have a value

# Auto-discover PM2.5 locations in Almaty. The original 45-station CSV remains
# a local bootstrap if discovery fails. No new model training is implied.
LIVE_DYNAMIC_STATIONS = os.getenv("TYNYS_DYNAMIC_STATIONS", "1").strip().lower() not in ("0", "false", "no", "off")
LIVE_CATALOG_INTERVAL_HOURS = max(1, int(os.getenv("TYNYS_CATALOG_INTERVAL_HOURS", "6")))
LIVE_CATALOG_MAX_AGE_HOURS = max(8, int(os.getenv("TYNYS_CATALOG_MAX_AGE_HOURS", "48")))
LIVE_MAX_CANDIDATE_STATIONS = max(3, min(500, int(os.getenv("TYNYS_MAX_CANDIDATE_STATIONS", "300"))))
LIVE_MAX_PAGES = max(1, min(15, int(os.getenv("TYNYS_CATALOG_MAX_PAGES", "10"))))
LIVE_REQUESTS_PER_MINUTE = max(5, min(50, int(os.getenv("TYNYS_OPENAQ_REQUESTS_PER_MINUTE", "45"))))
LIVE_WORKERS = max(1, min(4, int(os.getenv("TYNYS_OPENAQ_WORKERS", "3"))))
