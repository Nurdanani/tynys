# TYNYS

**Air quality monitoring and personalized guidance for Almaty**

TYNYS is a web application that combines PM2.5 measurements, weather data, machine learning, and location-based guidance. It displays monitoring stations on an interactive map, estimates PM2.5 concentrations 24 hours ahead, and provides informational recommendations based on a user's selected location and profile.

This repository contains the application, training notebooks, processed datasets, saved models, evaluation results, and project documentation.

## Features

- Interactive map of Almaty with address search, manual location selection, and browser geolocation.
- Dynamic discovery of PM2.5 monitoring stations through OpenAQ API v3.
- Recent measurements and weather data from OpenAQ and Open-Meteo when live sources are available.
- A 24-hour-ahead PM2.5 forecast produced by an XGBoost regression model.
- TreeSHAP explanations showing how input features contribute to a model prediction.
- Personalized, rule-based risk assessment and practical recommendations.
- English, Russian, and Kazakh interface options.
- Automatic fallback to a clearly labeled historical demonstration when live data cannot be used.
- Model evaluation, API tests, and a workflow for checking forecasts against later observations.

## How the data modes work

| Mode | Data source | Behavior |
| --- | --- | --- |
| `replay` | Historical CSV files | Runs without an OpenAQ key. All measurements and forecasts are labeled as historical. |
| `live` | OpenAQ and Open-Meteo | Uses current available station observations and weather forecasts if data quality checks pass. |
| Live fallback | Historical CSV files | Continues serving the demonstration if the live source is unavailable or insufficiently fresh. Attempts to restore live operation in the background. |

The live station catalog is discovered within a defined area around Almaty. It is refreshed periodically, and individual sensors are checked for recent usable PM2.5 readings. The default candidate cap is 300 stations. This is an operational limit, not a claim that 300 stations are currently active.

The default quality requirements include at least three reporting stations and a maximum observation age of eight hours. Data is checked again during periodic synchronization. Check `/health` to see which mode is currently active and whether synchronization has completed.

## Technology

- Python, FastAPI, Uvicorn
- Pandas, NumPy, scikit-learn, XGBoost
- SHAP for model interpretation
- Leaflet and OpenStreetMap for the map
- OpenAQ API v3 for air quality measurements
- Open-Meteo for weather history and forecasts
- Jupyter notebooks for data preparation, modeling, and evaluation

## System architecture

TYNYS uses a FastAPI backend to combine monitoring data, weather inputs, and a saved machine learning model. The frontend displays station measurements, location-based risk estimates, and explanations of the forecast.

```mermaid
flowchart TD
    A[OpenAQ API v3] --> B[Dynamic station discovery and data quality checks]
    W[Open-Meteo weather data] --> C[Feature preparation]
    B --> C
    H[Historical CSV data] --> F{Live data usable?}
    B --> F
    F -->|Yes| L[Live station measurements]
    F -->|No| R[Historical demo with visible label]
    L --> C
    R --> C
    C --> M[XGBoost PM2.5 forecast for +24 hours]
    M --> X[TreeSHAP feature explanations]
    M --> Q[Rule-based personal risk and guidance]
    U[Address, geolocation, and user profile] --> Q
    Q --> API[FastAPI endpoints]
    X --> API
    API --> UI[Leaflet map and multilingual web interface]
    M --> V[Saved forecasts and later validation]
```

The XGBoost model predicts air pollution rather than individual medical outcomes. TreeSHAP explains the model prediction. Personal risk estimates and recommendations follow separate rules. When live observations are unavailable or do not pass freshness checks, the application presents a clearly labeled historical demonstration instead of presenting archived readings as current data.

## Run locally

Python 3.12 is recommended. Keep the `data/`, `models/`, and `service/` directories together under the repository root.

### Windows PowerShell

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\service\requirements.txt
cd service
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001.

### macOS or Linux

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r service/requirements.txt
cd service
../.venv/bin/python -m uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001.

The application starts in historical demonstration mode unless live mode is configured.

## Enable live measurements

1. Copy `.env.example` to `.env` in the repository root.
2. Set `TYNYS_DATA_MODE=live`.
3. Add your own OpenAQ API key to `OPENAQ_API_KEY`.
4. Restart the server.
5. Open http://127.0.0.1:8001/health to check the active data mode and synchronization status.

Example `.env` settings:

```dotenv
TYNYS_DATA_MODE=live
OPENAQ_API_KEY=YOUR_OPENAQ_API_KEY
TYNYS_MODEL_VERSION=v2
TYNYS_CACHE_MIN=30
TYNYS_DYNAMIC_STATIONS=1
```

Get an API key from [OpenAQ Explorer](https://explore.openaq.org/). Do not commit `.env`, credentials, or locally generated private data. `.env.example` is provided as a configuration template.

An OpenAQ key does not guarantee a live forecast. The required sensors must also be accessible, have sufficiently recent readings, and provide enough data for the model. If these conditions are not met, TYNYS uses its historical demonstration without presenting old readings as current measurements.

## Machine learning approach

The primary prediction task is **PM2.5 concentration 24 hours ahead**, measured in µg/m³. The XGBoost model uses air quality history and engineered weather and temporal features. Model development and comparison are documented in `notebooks/`.

TreeSHAP is used to interpret the PM2.5 regression model. It is not a second prediction model. The personalized risk score and recommendations use separate, transparent rules and should not be interpreted as clinical predictions.

### Historical evaluation

Results recorded in `models/metrics_regression_v2.csv`:

| Model | MAE (µg/m³) | RMSE | R² |
| --- | ---: | ---: | ---: |
| XGBoost | 19.99 | 31.05 | 0.53 |
| Ridge | 22.14 | 33.00 | 0.47 |
| Random Forest | 22.35 | 34.31 | 0.43 |
| Persistence baseline | 25.97 | 40.39 | 0.21 |

These metrics describe the historical test set, not verified real-time performance. The historical evaluation uses observed weather at the target time, while live inference uses forecast weather. Results can therefore differ in deployment. Live predictions can be compared with later measurements through the project's validation workflow.

## API

FastAPI exposes interactive API documentation at `/docs`.

Selected endpoints:

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Application mode, source freshness, synchronization progress, and fallback details |
| `GET /stations` | Station data used by the application |
| `GET /nearest` | Nearest station for a supplied location |
| `GET /forecast` | PM2.5 forecast data |
| `GET /history` | Available PM2.5 history |
| `GET /forecast/explain` | Feature contributions for a forecast |
| `POST /predict` | Model prediction for a request |
| `POST /risk` | Personalized informational risk assessment |
| `POST /risk/compare` | Compare user profiles |
| `POST /risk/map` | Risk visualization data |
| `GET /model/quality` | Model evaluation information |
| `GET /model/live-validation` | Comparison of saved live forecasts with subsequent observations, when available |

## Run tests

From the repository root after installing dependencies:

```powershell
cd service
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe smoke_test.py
```

On macOS or Linux, replace `..\.venv\Scripts\python.exe` with `../.venv/bin/python`.

## Repository layout

```text
TYNYS/
  data/          Historical and prepared air quality data
  models/        Serialized models and evaluation metrics
  notebooks/     Data preparation, feature engineering, and training
  service/       FastAPI application and automated tests
  tools/         Data preparation and station catalog utilities
  docs/          Methodology, sources, scenarios, report, and slides
  .env.example   Sample configuration without credentials
  README.md      Project setup and overview
```

Additional documentation is available in `docs/REPRODUCE.md`, `docs/MODEL_CARD_3.md`, `docs/SOURCES.md`, and `docs/EXAM_CHECKLIST.md`.

## Limitations and responsible use

TYNYS is a research prototype and does not provide medical diagnoses. Its risk score is an informational heuristic rather than the probability of illness. Recommendations do not replace medical advice.

Air quality can vary between monitoring locations. Map shading between stations is an estimate rather than a direct measurement at every address. Sparse coverage, sensor outages, delayed observations, and inaccurate weather forecasts may reduce reliability.

Live data depends on external APIs and their availability, usage limits, and update schedules. The local historical mode remains available so the application can be demonstrated reproducibly when those services are unavailable.

## Data and reference services

- [OpenAQ](https://openaq.org/) and [OpenAQ API documentation](https://docs.openaq.org/)
- [Open-Meteo](https://open-meteo.com/)
- [OpenStreetMap](https://www.openstreetmap.org/copyright)
- Project source notes in `docs/SOURCES.md`


## Website and interactive map

The landing page is at `/`, and the interactive map, personal profile and ML explanations remain at `/app`. The landing page embeds `/app` in its Demo section. Website files: `service/app/index.html`, `service/app/static/`, translations: `service/app/i18n.py`. See `WEBSITE_UPDATE_RU.md`.
