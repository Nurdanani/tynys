# TYNYS Model Card (v3 service, v2 trained model)

**Task:** Regression forecast of PM2.5 concentration at individual monitoring stations in Almaty region, **24 h into the future**, µg/m³.

**Model:** Saved XGBoost regressor in `models/pm25_regressor_v2.joblib`. 41 features: current/historical PM2.5 by station and city, hourly/daily/season indicators, station coordinates, current meteorology and weather for target hour. The future meteorology field was originally observed in historical test data; this makes the holdout optimistic relative to production, where forecast weather is used.

**Historical results** (`models/metrics_regression_v2.csv`):

| Model | MAE µg/m³ | RMSE | R² |
|---|---:|---:|---:|
| XGBoost | 19.99 | 31.05 | 0.53 |
| Persistence baseline | 25.97 | 40.39 | 0.21 |

~23.0% lower MAE than persistence on the historic holdout. **Not yet verified live.** Live verification in `data/runtime/forecasts.sqlite` occurs only when a predicted future hour is later matched with an actual sensor observation; `/model/live-validation` gives count + MAE/RMSE or a pending status.

**Explainability:** XGBoost's native exact TreeSHAP (`pred_contribs`) on the same early-stopped trees as model inference; signed PM2.5 contributions sum to the *unclipped* regression output. These are descriptive model attributions, not causal pollution factors. The risk score (1–100), age adjustments and health advice are human-authored rules separate from the ML model: not medical prediction.

**Data integrity:** Replay is labeled as historic, and Live requires a key, recent PM2.5 observations, station coverage, compatible units and available forecast weather. No fabricated measurements. Station nearest to a user is only a spatial proxy, not a personal pollution sensor. Optional live sensor catalog refresh is in `tools/discover_live_stations.py`.

**Limitations:** Unknown representativeness / calibration of low-cost sensors; forecasts may be less accurate in winter inversions, dust, extreme episodes; 24h prediction is not an hourly forecast; historical MAE is not a calibrated prediction interval; client-side risk scores have no clinical validation; geo-based estimates may diverge sharply from user's street; data source can fail or lag; general station metadata may change; heuristic map shading is an interpolation of *scores* rather than a measured or certified pollution surface.

**Needed before public launch:** validate weather forecast feature fidelity, evaluate temporal and station-heldout test splits and live 24h accuracy, model uncertainty calibration using post-deployment residuals, professional clinical advice review, accessibility, privacy and security audit, production tile and geocoding providers, monitoring/rate limits.
