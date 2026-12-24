"""Source registry. Every piece of advice points to ids from here.

`checked` is the date the page was opened and compared with the advice text.
TEAM and DATA have no link: TEAM = assumption or general safety information of our team,
DATA = our own analysis of the collected measurements.
"""
CHECKED = "2026-12-19"

REFS = {
    "MOH_KZ": {
        "url": "https://www.inform.kz/ru/chto-delat-pri-povyshennoy-zadymlennosti-vozduha-pri-lesnyh-pozharah-rekomendacii-minzdrava_a4077910",
        "name": {
            "en": "Ministry of Health of Kazakhstan: recommendations for smoke episodes (forest fires), 12 June 2023, adapted for polluted air",
            "ru": "Минздрав РК: рекомендации при задымлении от лесных пожаров, 12.06.2023 (адаптировано для загрязнённого воздуха)",
            "kk": "ҚР Денсаулық сақтау министрлігі: орман өрттерінен болған түтін кезіндегі ұсынымдар, 12.06.2023 (ластанған ауаға бейімделген)",
        },
        "checked": CHECKED,
    },
    "KGM": {
        "url": "https://www.inform.kz/ru/neblagopriyatnie-meteousloviya-ozhidayutsya-v-almati-i-taldikorgane-94e2ab",
        "name": {
            "en": "Kazhydromet: recommendations for unfavourable meteorological conditions (via Kazinform)",
            "ru": "Казгидромет: рекомендации при неблагоприятных метеоусловиях (Kazinform)",
            "kk": "Қазгидромет: қолайсыз метеорологиялық жағдайдағы ұсынымдар (Kazinform)",
        },
        "checked": CHECKED,
    },
    "SEC": {
        "url": "https://www.zakon.kz/sovety/6396558-chto-delat-pri-zadymlenii-naselennykh-punktov-izza-lesnykh-pozharov.html",
        "name": {
            "en": "Sanitary and epidemiological control office (Sarkand district): advice for residents during smoke (Zakon.kz)",
            "ru": "Управление санитарно-эпидемиологического контроля Саркандского района: советы населению при задымлении (Zakon.kz)",
            "kk": "Сарқан аудандық санитариялық-эпидемиологиялық бақылау басқармасы: түтін кезіндегі халыққа кеңестер (Zakon.kz)",
        },
        "checked": CHECKED,
    },
    "EPA_AQI": {
        "url": "https://www.epa.gov/system/files/documents/2024-02/pm-naaqs-air-quality-index-fact-sheet.pdf",
        "name": {
            "en": "US EPA: updated Air Quality Index for PM2.5 (breakpoints in force since 6 May 2024)",
            "ru": "US EPA: обновлённый индекс качества воздуха для PM2.5 (границы с 6 мая 2024 г.)",
            "kk": "US EPA: PM2.5 бойынша жаңартылған ауа сапасы индексі (2024 жылғы 6 мамырдан бастап)",
        },
        "checked": CHECKED,
    },
    "EPA_STRESS": {
        "url": "https://www.airnow.gov/sites/default/files/2023-03/coping-with-the-stress-of-wildfire-smoke.pdf",
        "name": {
            "en": "US EPA factsheet: Coping with the Stress of Wildfire Smoke (March 2023)",
            "ru": "US EPA: Как справляться со стрессом из-за дыма пожаров (март 2023)",
            "kk": "US EPA: Өрт түтінінен болатын күйзелісті жеңу (2023 жылғы наурыз)",
        },
        "checked": CHECKED,
    },
    "AHS": {
        "url": "https://www.albertahealthservices.ca/assets/info/amh/if-amh-mhpip-disaster-wildfire-smoke-mental-health-public.pdf",
        "name": {
            "en": "Alberta Health Services: Wildfire Smoke and Your Mental Health",
            "ru": "Alberta Health Services: Дым пожаров и ваше психическое здоровье",
            "kk": "Alberta Health Services: Өрт түтіні және психикалық денсаулық",
        },
        "checked": CHECKED,
    },
    "WHO": {
        "url": "https://www.who.int/news-room/q-a-detail/who-global-air-quality-guidelines",
        "name": {
            "en": "WHO global air quality guidelines 2021 (PM2.5: 15 ug/m3 for 24 hours)",
            "ru": "ВОЗ: глобальные рекомендации по качеству воздуха 2021 (PM2.5: 15 мкг/м3 за 24 часа)",
            "kk": "ДДҰ: ауа сапасы жөніндегі жаһандық нұсқаулық 2021 (PM2.5: 24 сағатқа 15 мкг/м3)",
        },
        "checked": CHECKED,
    },
    "EPA_PM": {
        "url": "https://www.airnow.gov/sites/default/files/2023-03/air-quality-guide-for-particle-pollution_0.pdf",
        "name": {
            "en": "US EPA: Air Quality Guide for Particle Pollution (2023)",
            "ru": "US EPA: руководство по загрязнению воздуха частицами (2023)",
            "kk": "US EPA: ауаның бөлшектермен ластануы жөніндегі нұсқаулық (2023)",
        },
        "checked": "2026-12-24",
    },
    "EPA_BROCHURE": {
        "url": "https://des.sc.gov/sites/des/files/Library/ML-025309.pdf",
        "name": {
            "en": "US EPA: Particle Pollution and Your Health",
            "ru": "US EPA: загрязнение частицами и ваше здоровье",
            "kk": "US EPA: бөлшектермен ластану және денсаулығыңыз",
        },
        "checked": "2026-12-24",
    },
    "ALLERGY_UK": {
        "url": "https://www.allergyuk.org/resources/outdoor-air-quality-factsheet",
        "name": {
            "en": "Allergy UK: Outdoor Air Quality factsheet",
            "ru": "Allergy UK: памятка о качестве наружного воздуха",
            "kk": "Allergy UK: сыртқы ауа сапасы туралы жадынама",
        },
        "checked": "2026-12-24",
    },
    "DATA": {
        "url": None,
        "name": {
            "en": "Our own analysis of the collected PM2.5 measurements (daily pattern)",
            "ru": "Наш анализ собранных измерений PM2.5 (суточный ход)",
            "kk": "Жиналған PM2.5 өлшемдерін өзіміздің талдауымыз (тәуліктік заңдылық)",
        },
        "checked": CHECKED,
    },
    "TEAM": {
        "url": None,
        "name": {
            "en": "Assumption of the project team / general safety information (not taken from a document)",
            "ru": "Допущение команды проекта / общая информация о безопасности (не из документа)",
            "kk": "Жоба тобының болжамы / жалпы қауіпсіздік ақпараты (құжаттан алынбаған)",
        },
        "checked": CHECKED,
    },
}


def describe(ids, lang: str) -> list:
    """Source ids -> list of {id, name, url} for one language."""
    out = []
    for i in ids:
        r = REFS[i]
        out.append({"id": i, "name": r["name"][lang], "url": r["url"]})
    return out
