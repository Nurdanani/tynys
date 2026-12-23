# TYNYS Final (v3.1) — Live ML, dynamic stations & transparent validation

**Финальная версия (v3.1):** карта OSM без CARTO API-key, Live-обновление OpenAQ в фоне и обновление страницы каждые 2 минуты, проверка свежести показаний, обновляемый каталог станций, история измерений + одна точка +24h прогноза, объяснения TreeSHAP, историческая оценка качества и накопление честной Live-валидации. **Свежие измерения требуют личного ключа OpenAQ и доступа в сеть; без них проект показывает явно обозначенное архивное демо.**

**Публикация на GitHub:** `GITHUB_PUBLISH_RU.md`. **Начать с Windows:** `docs/LIVE_SETUP_WINDOWS.md`. **Для защиты:** `docs/DEMO_3.md`, `docs/MODEL_CARD_3.md`.

# TYNYS — качество воздуха и персональные рекомендации для Алматы

**Machine Learning System Design · финальный проект**

TYNYS — веб-сервис с картой станций, прогнозом PM₂.₅ на 24 часа и персонализированными *информационными* рекомендациями по возрасту, факторам здоровья и самочувствию. Не медицинский диагноз и не назначение лекарств.

## Быстрый запуск — без API-ключа (Windows / macOS / Linux)

Python 3.12 (рекомендуется). Разархивируйте **всю папку**, не перемещая `models/` и `data/`.

```powershell
# В терминале из корневой папки проекта
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r service/requirements.txt
cd service
python -m uvicorn app.main:app --reload
```

Перейти в браузере на **http://127.0.0.1:8000**. Тестовая карта работает в **архивном режиме `replay`**, используя подготовленные данные за ноябрь 2026 года. Значения на ней НЕ являются текущими. Интерфейс об этом сообщает.

Если на Windows PowerShell не разрешена активация окружения, можно выполнить `.venv\Scripts\python.exe -m pip install -r service/requirements.txt`, затем `cd service` и `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.

## Актуальные данные OpenAQ: нужен ли новый ключ?

`OpenAQ` — открытая платформа мониторинга воздуха. **Не путайте с OpenAI или OpenAPI.** Серверу требуется **OPENAQ_API_KEY** для запросов OpenAQ v3; браузеру ключ не нужен.

1. Скопируйте `.env.example` в `.env` **в корень проекта**, рядом с `Dockerfile`.
2. Поменяйте `TYNYS_DATA_MODE=replay` на `TYNYS_DATA_MODE=live`.
3. Вставьте **свой действующий** ключ: `OPENAQ_API_KEY=...` (без лишних пробелов и кавычек).
4. Перезапустите Uvicorn. Проверьте `python service/check_live.py` (из корня).
5. `http://127.0.0.1:8000/health` покажет фактический режим данных и причину отката в деморежим, если live недоступен.

**Новый ключ нужен только при 401/невалидном ключе или после его компрометации.** Ключ был найден в исходном ZIP, поэтому для безопасности разумно перевыпустить его в кабинете OpenAQ. В готовом архиве ключа **нет**. **Никогда не публикуйте `.env` в GitHub.**

Live-режим зависит от сети, доступности OpenAQ и Open-Meteo, достаточности свежих измерений станций и ограничений API. На первом запуске обновление может занимать время. При недоступности live выполняется явный переход к историческому набору данных, а не показ фиктивных «текущих» прогнозов. Проверка внешнего API на вашем компьютере обязательна.

## Как пользоваться

1. Введите адрес в Алматы — выберите найденный результат; или нажмите на карте; или выберите «Моё местоположение». Для адресов нужен интернет (геокодирование OpenStreetMap Nominatim). Можно также указать **координаты** (`43.238, 76.945`) прямо в поле поиска.
2. Интерфейс покажет **ближайшую станцию и расстояние по прямой**. При расстоянии более 8 км появится предупреждение о низкой точности пространственной оценки. Название найденной улицы не считается станцией.
3. Укажите возраст и при желании факторы здоровья (сердечные/лёгочные заболевания, недавняя операция, постоянные лекарства и др.) и самочувствие. Нажмите кнопку расчёта.
4. Сервис покажет оценку риска (1–100, **эвристическая шкала команды**, не вероятность заболевания), PM₂.₅ сейчас/завтра, рекомендации с ссылками на первоисточники, психологическое благополучие и сравнение нескольких сценариев людей.

Геолокация требует разрешения браузера и **HTTPS** или `localhost` / `127.0.0.1` (на ноутбуке точность может быть низкой). При геолокации показывается точность в метрах; можно вручную выбрать точку. Для картографических тайлов Leaflet/OpenStreetMap и поиска адресов необходим интернет.

Геокодер использует публичный Nominatim, соблюдая ограничение ~1 запроса/с и кеширование. **Для массового продакшен-сервиса нужен собственный геокодер или коммерческий провайдер.** Автодополнение по каждому символу не применяется.

## Архитектура (end-to-end ML system)

```mermaid
flowchart LR
    A[OpenAQ: hourly PM2.5] --> C[Cleaning / lag & rolling features]
    B[Open-Meteo: weather] --> C
    C --> D[XGBoost regression: PM2.5 +24h]
    D --> E[EPA AQI category / team risk heuristic]
    F[Address / geolocation] --> G[Nearest available station: haversine]
    G --> E
    H[Age, conditions, medication, wellbeing] --> E
    E --> I[Rule-based advice and source citations]
    I --> J[FastAPI /risk /nearest /risk/map]
    J --> K[Leaflet 3-language UI]
```

**Важно:** XGBoost прогнозирует *PM₂.₅ в районе станций*, не индивидуальные заболевания. Персональный балл и рекомендации — **правила, разработанные командой**, а не обученная клиническая модель. Поле цвета между станциями — иллюстративная интерполяция (IDW), не измерение на каждом пикселе.

## Модель и результаты (архивный тестовый набор)

| Алгоритм | MAE (µg/m³) | RMSE | R² |
|---|---:|---:|---:|
| XGBoost | 19.99 | 31.05 | 0.53 |
| Persistence baseline | 25.97 | 40.39 | 0.21 |

Результаты из `models/metrics_regression_v2.csv`, см. `notebooks/03_modeling_v2.ipynb`. Ограничение: при обучении использовалась наблюдавшаяся погода на t+24, тогда как в live-прогнозе используются прогнозные значения. Качество в реальном времени может быть хуже, особенно при сильном загрязнении. *Не заявляйте клиническую точность.*

## Структура проекта

- `service/app/` — FastAPI, геокодер, карта, прогноз, scoring, советы, i18n;
- `service/tests/` — тесты API, признаков, сценариев, безопасности ответов;
- `models/*_v2.*` — актуальные обученные модели и метрики;
- `data/demo/pm25_recent.csv` — компактный офлайн-снимок для повторяемого показа;
- `data/raw/openaq/`, `data/raw/weather_hourly.csv`, `data/processed/features_v2.csv.gz` — исходные и подготовленные данные для анализа и проверки модели;
- `notebooks/` — три актуальных notebook: сбор, очистка/признаки, моделирование;
- `docs/SOURCES.md`, `docs/SCENARIOS.md`, `docs/COVERAGE.md` — аргументация рекомендаций, сценарии, покрытие;
- `docs/EXAM_CHECKLIST.md` — соответствие требованиям защиты.

Старые дубликаты, .git-история, кеши, внутренние telemetry/hook файлы, v1-модели и реальный `.env` удалены из ZIP.

## Тестирование и API

```bash
cd service
python -m pytest -q
python smoke_test.py
```

Основные маршруты: `GET /health`, `GET /forecast`, `GET /stations`, `GET /nearest?lat=&lon=`, `GET /geocode?q=&lang=ru`, `POST /predict`, `POST /risk`, `POST /risk/map`, `POST /risk/compare`, `GET /docs`.

## Ответственное применение

Применение не заменяет врача. Результат зависит от близости станции, доступности наблюдений, качества метеопрогноза и введённого профиля. Медикаменты нельзя отменять, менять дозировки или назначать на основании этой системы. Рекомендации содержат ссылки и прозрачную пометку командных допущений. Персональные ответы не сохраняются сервером. Публичные датасеты могут отличаться по времени и охвату. Подробнее см. `docs/SOURCES.md`.

### Dynamic OpenAQ catalog (v3.1)

In Live mode TYNYS automatically queries paginated `GET /v3/locations?bbox=...&parameters_id=2`
for all PM2.5 locations within the Almaty region (capped at 300 candidates by default
for API stability). Catalog refresh occurs every 6 hours; only locations with actual
recent PM2.5 measurements are used for the Live forecast. Calls are throttled to
45 OpenAQ requests/minute across three workers. Initial synchronization can take
several minutes on a large network; users see the working, clearly labelled
historical demonstration until the Live model is ready. `GET /health` includes
`live.catalog_candidates`, `live.reporting_stations`, and catalog diagnostics.
This does not retrain the model or guarantee more precise forecasts.
