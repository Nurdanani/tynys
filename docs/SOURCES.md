# Sources and how they were checked

Date of the check: **2026-12-19**. Every piece of advice in the service carries source ids; the ids are described in
`service/app/refs.py` and shown to the user as a numbered list of sources.

## The documents

| Id | Document | How it was checked |
|---|---|---|
| MOH_KZ | Ministry of Health of Kazakhstan, recommendations for smoke from forest fires (12 June 2023, Kazinform page) | Whole page opened and read. It is written for wildfire smoke, not for urban winter smog: we adapt it and say so in the interface. |
| KGM | Kazhydromet recommendations for unfavourable meteorological conditions (Kazinform page about Almaty and Taldykorgan) | Text read in search results. Open the page once more before submission. |
| SEC | Sanitary and epidemiological control office of the Sarkand district: advice during smoke (Zakon.kz) | Text read in search results. Open the page once more before submission. |
| EPA_AQI | US EPA fact sheet on the updated PM2.5 Air Quality Index (February 2024) | PDF opened. Confirmed limits: Good 0-9.0, Moderate 9.1-35.4, Unhealthy for sensitive groups 35.5-55.4, Unhealthy 55.5-125.4, Very unhealthy 125.5-225.4, Hazardous 225.5+, in force since 6 May 2024. |
| EPA_STRESS | US EPA factsheet "Coping with the Stress of Wildfire Smoke" (March 2023) | PDF opened and read (causes of stress, signs, self-care, staying connected, children, when to ask for help). |
| AHS | Alberta Health Services, "Wildfire Smoke and Your Mental Health" | PDF opened and read (isolation, sleep, breathing exercise, activity indoors, older adults). |
| WHO | WHO global air quality guidelines 2021: PM2.5 24-hour guideline 15 ug/m3 | Value seen in a summary of the guidelines. **Open the WHO page and confirm the value before submission.** |
| DATA | Our own analysis of the collected PM2.5 measurements | Daily pattern from notebook 02 (minimum between about 05:00 and 15:00, evening peak). |
| TEAM | Assumptions of the team and general safety information | Not taken from a document. Shown to the user as such. |

The EPA and Alberta documents are about wildfire smoke. The mechanisms they describe (limited outdoor life, isolation,
broken routines, worry about the air) are the same for long periods of polluted air, and the interface says where
the advice comes from. The earlier version cited a page of the Atyrau regional department of sanitary control; that page could
not be opened and was **removed**, together with the statements that only it supported (a claim about the placenta, a general
advice "avoid stress", the advice on masks).

## Advice and its sources

| Advice id | Sources | What it relies on |
|---|---|---|
| `good_day` | EPA_AQI | Category 'Good' (0-9.0 ug/m3) of the 2024 EPA index. |
| `moderate_all` | TEAM | Team wording for the 'Moderate' category. |
| `who_exceed` | WHO | WHO 24-hour guideline 15 ug/m3; the ratio is calculated. |
| `limit_time_outdoors` | KGM | Kazhydromet: reduce time outdoors, especially near highways. |
| `limit_exertion` | KGM | Kazhydromet: limit physical load outdoors, do sport indoors. |
| `no_outdoor_sport` | MOH_KZ, KGM | Ministry of Health: no physical activity outdoors when the air is polluted; Kazhydromet: sport indoors. |
| `stay_in_very_high` | MOH_KZ | Ministry of Health: avoid walks, stay indoors with closed windows (heart and breathing diseases). |
| `child_no_long_walks` | KGM, EPA_STRESS | Kazhydromet: children avoid long walks; EPA factsheet: meet in places with cleaner indoor air. |
| `child_stay_in` | MOH_KZ | Ministry of Health: pregnant women and children should not go out onto a polluted street. |
| `pregnant_no_long_walks` | KGM | Kazhydromet: pregnant women avoid long walks. |
| `pregnant_stay_in` | MOH_KZ | Ministry of Health: pregnant women and children should not go out onto a polluted street. |
| `older_limit` | MOH_KZ | Ministry of Health: older people are more sensitive (risk of heart and lung disease). |
| `windows_closed` | MOH_KZ, SEC | Ministry of Health: windows and doors closed; Sarkand office: do not open windows, especially at night and early morning. |
| `indoor_air` | MOH_KZ, SEC | Ministry of Health: air conditioner with a clean filter; Sarkand office: air conditioning and air cleaning. |
| `damp_cloth_water` | MOH_KZ, SEC | Ministry of Health and Sarkand office: damp cloth on windows, containers of water, wet cleaning. |
| `no_indoor_sources` | MOH_KZ | Ministry of Health: avoid candles, fireplaces, gas stoves, vacuuming; smoking pollutes the air. |
| `car` | MOH_KZ | Ministry of Health: car air conditioner with windows closed; no running engine in a closed garage. |
| `fluids` | MOH_KZ, TEAM | Ministry of Health: 2-3 litres a day for adults (water, unsweetened herbal and green tea). The doctor caveat is ours. |
| `fluids_child` | MOH_KZ | Ministry of Health: young children plain boiled water; infants more frequent breastfeeding. |
| `mask` | TEAM | General public-health practice, NOT from the Kazakh documents (marked TEAM). |
| `daytime_hours` | DATA | Our own analysis: hourly pattern of the collected PM2.5 (peak about 20:00, minimum 05:00-15:00 local). |
| `outdoor_plan` | KGM, DATA | Kazhydromet (sport indoors) plus our hourly pattern. |
| `chronic_meds` | KGM, MOH_KZ | Kazhydromet and Ministry of Health: people with chronic heart, lung, diabetic or allergic disease carry the prescribed medicines. |
| `chronic_bp` | MOH_KZ | Ministry of Health: heart disease, diabetes, chronic lung disease, allergy: measure blood pressure at least twice a day; see a doctor if it stays high. |
| `chronic_follow_doctor` | MOH_KZ | Ministry of Health: follow the doctor's prescriptions strictly. |
| `no_self_change` | TEAM | Our safety rule: the service never advises on doses (marked TEAM). |
| `asthma_plan` | TEAM | General medical practice (TEAM), not from the cited documents. |
| `heart_symptoms` | TEAM | General medical practice (TEAM), not from the cited documents. |
| `surgery_doctor` | TEAM | Our safety rule: refer to the doctor (TEAM). |
| `first_signs_help` | MOH_KZ | Ministry of Health: at the first signs of feeling unwell seek medical help. |
| `emergency` | TEAM | Emergency numbers of Kazakhstan: 103 ambulance, 112 rescue (TEAM, general information). |

## Things that must be confirmed by people

1. Kazakh texts: proofread by a native speaker (especially the health advice).
2. WHO value, KGM and SEC pages: open once and compare with the wording in `i18n.py`.
3. The factors that raise the personal score (`service/app/risk.py`) are design assumptions, not clinical values.
   They are described as such in the interface.
