# Final Exam — Machine Learning System Design

Required deliverables from teacher: **presentation**, **written report (8–10 pages PDF)**, **GitHub repo link (on page 2 of the report)**. The project bundle now includes `docs/TYNYS_3_Final_Presentation.pptx` (12 slides), `docs/TYNYS_3_Final_Report.pdf` (9 pages) and GitHub-ready code. GitHub publication **must still be performed by the user** and the real URL inserted on page 2 of the report before submission.

| Evaluation area | Where to demonstrate |
|---|---|
| Relevance | Almaty PM₂.₅ air risk, sensitive groups, public value (README) |
| Novelty | 24h station forecast + age/health wellbeing + local map + interpretable rules |
| Related work | `docs/SOURCES.md` (+ cite other forecasting methods in presentation) |
| Data | `data/raw`, `data/processed`, notebooks 01/02 |
| Preprocessing | notebook 02; `service/app/features.py` |
| Algorithm | XGBoost regression; notebook 03 and metrics csv |
| Metrics | MAE 19.99, RMSE 31.05, R² 0.53 on historical test split |
| Architecture | Mermaid pipeline in README; `service/app/main.py` endpoints |
| Front perspective | Map -> address/location -> nearest sensor -> profile -> risk -> advice |
| Visualization | Station map, coloured interpolation, side by side persona comparison |
| Limitations | Replay vs live, sparse monitors, weather forecast mismatch, nonclinical risk |
| Reproducibility | 3 notebooks, v2 models, data, 61 tests (local run) |

## A ready project-demo script

1. Start in replay (`uvicorn app.main:app --reload`) and show "Архивные данные (демо)".
2. Enter coordinates `43.238, 76.945` (works without geocoder), see nearest station and distance.
3. Choose age 30 and no conditions. Run risk; open advice + sources.
4. Switch to age 70 + heart condition + medication; run the same point, explain *team-defined* score is more conservative and adds condition-specific advice.
5. Open wellbeing / five personas; show multilingual RU/KK/EN.
6. Show `/health`, `/docs`, regression metrics and feature parity tests.
7. Disclose the missing real-time and medical-model validation; do not label a demo snapshot as live air data.

## Priorities before a real public launch

- Validate live OpenAQ credentials, API quotas and station freshness on the deployment network;
- Validate spatial interpolation versus withheld measured stations, not only at selected monitors;
- Evaluate calibration of PM₂.₅ predictions in live conditions and alert false negatives;
- Review all health guidance with medical/public-health professionals; evaluate accessibility and user comprehension;
- Set up uptime monitoring, production geocoding (not public Nominatim), source updates, and privacy review.
