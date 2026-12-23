"""Address search for the map. Uses OpenStreetMap Nominatim (free, no key).
The browser calls our /geocode, not Nominatim directly: we send a proper User-Agent, keep to
1 request per second and cache answers (Nominatim usage policy)."""
import threading
import time

import requests

NOMINATIM = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "Tynys-university-project/1.0 (student air quality project, Almaty)"
VIEWBOX = "76.4,43.6,77.5,42.9"      # left,top,right,bottom around Almaty; results are limited to it

_cache: dict = {}
_lock = threading.Lock()
_last = [0.0]


def _variants(q: str):
    """Try a plain street address and a city-qualified form; never invent coordinates."""
    raw = " ".join(q.split())[:120]
    if "алмат" in raw.lower() or "almat" in raw.lower():
        return [raw]
    return [f"{raw}, Алматы, Казахстан", raw]


def search(q: str, lang: str = "ru", http=requests, sleep=time.sleep,
           clock=time.monotonic, limit: int = 5) -> list:
    q = " ".join(q.split())[:120]
    if len(q) < 3:
        return []
    key = (q.casefold(), lang)
    with _lock:
        if key in _cache:
            return _cache[key]
        for attempt, variant in enumerate(_variants(q)):
            wait = 1.1 - (clock() - _last[0])
            if wait > 0:
                sleep(wait)
            _last[0] = clock()
            resp = http.get(NOMINATIM,
                params={"q": variant, "format": "jsonv2", "limit": limit,
                        "countrycodes": "kz", "viewbox": VIEWBOX, "bounded": 1,
                        "accept-language": lang},
                headers={"User-Agent": USER_AGENT, "Accept-Language": lang}, timeout=12)
            resp.raise_for_status()
            data = resp.json()
            if data:
                result = [{"name": x["display_name"], "lat": float(x["lat"]),
                           "lon": float(x["lon"])} for x in data
                          if 42.75 <= float(x["lat"]) <= 43.65 and 76.3 <= float(x["lon"]) <= 77.65]
                if result:
                    _cache[key] = result
                    return result
        _cache[key] = []
        return []
