# Tynys service (stage 1)

Station-level 24 h PM2.5 forecast API on top of the models from `models/`.

```bash
cd service
pip install -r requirements.txt
uvicorn app.main:app --reload      # docs: http://127.0.0.1:8000/docs
pytest -q                          # feature parity with the notebooks + API tests
```

| Endpoint | What it does |
|---|---|
| `GET /health` | status, model version, newest forecast time |
| `GET /stations` | the 45 selected stations |
| `GET /forecast?as_of=` | forecast for all stations (map data) |
| `POST /predict` | `{"sensor_id": ...}` or `{"lat":..,"lon":..}` -> nearest station forecast |

Data mode is `replay` (the collected CSV files; `as_of` = "now"). Live OpenAQ + Open-Meteo is stage 2.
Important: `app/features.py` must stay identical in logic to `notebooks/02_cleaning_and_features_v2.ipynb`.
Known small train/serve difference: gaps of 1-3 h right before "now" cannot be interpolated (no future values).
