# TYNYS — 4-minute exam demonstration script

## Before the demo

Start `cd service`, `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001`; open `http://127.0.0.1:8001/health` and verify `data_mode`. If it says replay, **state explicitly** it is historic demo. Never claim real-time observations without checking their times.

1. **0:00–0:35 — Problem and product.** "In Almaty the same air can create different informational risks for different people. TYNYS combines station PM2.5, weather, a trained XGBoost predictor, and rule-based personal guidance." Show the map and station markers.
2. **0:35–1:15 — Location and distance.** Search for an address or input `43.238, 76.945`; view the nearest station name and the straight-line distance. Point out that the map cannot know pollution at the exact window of every apartment.
3. **1:15–2:00 — The ML layer.** Set age 30, select a point and calculate. Show measured PM2.5 vs a **single** forecast for the next day, the PM2.5 history chart and the 'ML' tab. Explain TreeSHAP signs: which model features moved the predicted value relative to baseline. Do not mistake individual feature contribution for causal proof.
4. **2:00–2:40 — Personalized risk.** Change profile to age 70 + heart disease and calculate again for the exact same station. Compare team-designed risk-score and recommendation changes. Explain it is an **informational, rule-based** risk score — not a medical diagnosis or individualized prescriptions.
5. **2:40–3:25 — Evidence.** Open `/model/quality`: historical MAE 19.99 vs persistence 25.97. Open `/model/live-validation`: initially pending until 24h live predictions can be verified. If Live is active, show `/health` observation timestamp and refresh status. This is a key element of scientific honesty.
6. **3:25–4:00 — Impact and limitations.** Show RU/KK/EN, cite sources, discuss weather/monitoring limits, follow-up research and ethical precautions. "The work is not just a map: it is a reproducible end-to-end forecasting service."

## Q&A to prepare

**Is this real AI?** Yes, XGBoost is a trained ML regressor for future PM2.5. The personalization is explicitly rule-based, not claimed to be a medically trained network.

**Why 24 hours?** It is the horizon of our labeled training target; a continuous line between now and tomorrow is not an hourly forecast.

**What happens when Live fails?** The API clearly labels archive mode rather than fabricating fresh measurements. `/health` exposes the reason.

**How do you know quality?** Historic benchmark is shown, and a forward-in-time live verification mechanism compares predictions with subsequently measured sensor readings. No validated live metric exists until enough observations arrive.

**Why not every street?** Monitors are spatially sparse. TYNYS uses nearest stations, reports distances and does not misrepresent interpolated map shading as observed air.
