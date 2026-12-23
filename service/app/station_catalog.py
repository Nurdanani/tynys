"""Discovery/validation of real PM2.5 monitoring locations in Almaty.

OpenAQ v3 /locations supports bbox, parameters_id=2 and pagination. This
module intentionally does not call the network on import or overwrite the
training dataset. A location is a physical station; select one compatible
PM2.5 sensor per location so colocated duplicate probes don't inflate counts.
"""
from datetime import timezone

import pandas as pd

# WGS84: west, south, east, north. Includes Almaty and immediate suburbs.
ALMATY_BBOX = (76.55, 43.02, 77.35, 43.56)
COLUMNS = ["sensor_id", "name", "lat", "lon"]


def parse_locations(locations, now=None, max_age_hours=48, bbox=ALMATY_BBOX):
    """Return one geographically valid PM2.5 µg/m³ sensor per fixed location.

    datetimeLast is for the *location*, not necessarily the PM2.5 sensor.
    The actual PM2.5 freshness check happens when fetching hourly values.
    """
    now = pd.Timestamp.now(tz="UTC") if now is None else pd.Timestamp(now)
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    else:
        now = now.tz_convert("UTC")
    west, south, east, north = bbox
    selected = []
    visited_locations = set()
    for loc in locations:
        if not isinstance(loc, dict) or loc.get("isMobile") is True:
            continue
        loc_id = loc.get("id")
        if loc_id is not None and loc_id in visited_locations:
            continue
        coords = loc.get("coordinates") or {}
        try:
            lat, lon = float(coords["latitude"]), float(coords["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (south <= lat <= north and west <= lon <= east):
            continue
        stamp = loc.get("datetimeLast") or {}
        utc = stamp.get("utc") if isinstance(stamp, dict) else None
        if utc:
            t = pd.to_datetime(utc, utc=True, errors="coerce")
            if pd.isna(t) or (now - t).total_seconds() / 3600 > max_age_hours:
                continue
        sensors = []
        for sensor in loc.get("sensors") or []:
            param = sensor.get("parameter") or {}
            pname = str(param.get("name", "")).lower().replace(".", "").replace("_", "")
            try:
                is_pm25 = int(param.get("id")) == 2
            except (TypeError, ValueError):
                is_pm25 = pname == "pm25"
            unit = str(param.get("units", "")).lower().replace("µ", "u").replace("μ", "u").replace("³", "3").replace(" ", "")
            # Must represent micrograms / cubic metre, not g/m3 or mg/m3.
            if not is_pm25 or not (unit.startswith(("ug/", "ugm-", "ugm3")) and ("3" in unit or "m-" in unit)):
                continue
            try:
                sid = int(sensor["id"])
                if sid > 0:
                    sensors.append(sid)
            except (KeyError, ValueError, TypeError):
                continue
        if not sensors:
            continue
        # Stable choice per location. If it later goes silent the location will
        # not be counted as fresh, instead of inventing another measurement.
        selected.append({"sensor_id": min(sensors),
                         "name": str(loc.get("name") or f"OpenAQ {loc_id or min(sensors)}"),
                         "lat": lat, "lon": lon})
        if loc_id is not None:
            visited_locations.add(loc_id)
    return pd.DataFrame(selected, columns=COLUMNS).drop_duplicates("sensor_id").reset_index(drop=True)


def spatially_balanced_subset(stations: pd.DataFrame, limit: int) -> pd.DataFrame:
    """Greedy farthest-point coverage when the API has more sites than our cap.

    Distance here is only for candidate selection (not a geographic forecast).
    Avoid selecting the first `limit` API IDs, which could cluster in one area.
    """
    if len(stations) <= limit:
        return stations.reset_index(drop=True)
    import numpy as np
    xy = stations[["lat", "lon"]].to_numpy(dtype=float, copy=True)
    xy[:, 1] *= np.cos(np.deg2rad(xy[:, 0].mean()))
    center = xy.mean(axis=0)
    chosen = [int(np.argmin(((xy - center) ** 2).sum(axis=1)))]
    best_dist = ((xy - xy[chosen[0]]) ** 2).sum(axis=1)
    best_dist[chosen[0]] = -1
    for _ in range(limit - 1):
        j = int(np.argmax(best_dist))
        chosen.append(j)
        newer = ((xy - xy[j]) ** 2).sum(axis=1)
        best_dist = np.minimum(best_dist, newer)
        best_dist[chosen] = -1
    return stations.iloc[chosen].reset_index(drop=True)
