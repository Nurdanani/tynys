## TYNYS 3.1 — Dynamic Live Stations (2026-12-24)

- Dynamic OpenAQ v3 PM2.5 catalog for Almaty (bounding-box search, paginated results, correct microgram units, deduplication of colocated sensors per location).
- Background updates every 6 hours, cached CSV independent from training files; auto fallback on catalog API error.
- Limited concurrency (3 workers) and API request rate (45/min) prevent runaway requests; first Live sync can take several minutes when the catalog is large.
- Live map uses only sensors with actual PM2.5 readings in the freshness window. Archive fallback still works automatically and is never labelled as today's air.
- /health reports dynamic discovery and active sensor counts even while replay mode is shown.
- The single ML forecast is +24h with XGBoost; native TreeSHAP explains it. No claim of multiple prediction horizons or externally verified Live accuracy.

# Change log — December 2026

- Removed telemetry hooks, hidden `.git` history, Python caches, unused v1 models and duplicate notebooks.
- Removed the original `.env` containing a private API key. Only a blank `.env.example` remains.
- Fixed configuration: Uvicorn now loads root `.env`; mode is explicit (`replay` by default, `live` only with `TYNYS_DATA_MODE=live`).
- Added compact historical demo PM₂.₅ dataset for quick and stable offline tests. Kept raw station CSVs and current v2 features for ML reproducibility.
- Fixed live-data outage handling: explicitly labeled archive fallback instead of an empty UI.
- Address lookup now adds Almaty context and returns nearest model-eligible air monitoring station and distance; map selection and geolocation use `/nearest`.
- Improved location permission and accuracy messages; added direct `lat, lon` input mode.
- Redesigned UI with responsive clear steps, accessible profile factors, 24h forecasting horizon and source/time labels.
- Kept source-linked medical/safety recommendations, wellbeing and persona comparisons; no medicine dosage changes or medical diagnosis.
- Added test coverage for nearest monitoring station consistency and address mapping; 58 pytest tests passed in this environment.

**Known constraints:** live data needs network and a valid OpenAQ key; Nominatim addresses need internet, and may not return every street. Geolocation cannot be guaranteed to be accurate on every desktop/browser. Browser end-to-end external geocoding / live OpenAQ was not verified here. The 1–100 personalized score is a rule-based project heuristic, not a clinical score.
