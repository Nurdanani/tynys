"""Personal health risk score (1-100) and advice.

RULE-BASED part (no patient data). Sources of the advice texts:
  [МЗ РК] Department of Sanitary and Epidemiological Control of Atyrau region, "Рекомендации для населения", 19.09.2025
          https://www.gov.kz/org/departament-kkbtu-atyrau/press/news/details/1071420?lang=ru
  [KGM]   Kazhydromet advice for unfavourable meteorological conditions, as published by Kazinform
          https://www.inform.kz/ru/neblagopriyatnie-meteousloviya-ozhidayutsya-v-almati-i-taldikorgane-94e2ab
  [EPA]   US EPA AQI for PM2.5, breakpoints of 2024, and advice for each category
          https://vlab.noaa.gov/documents/17693964/19049421/AQI+and+PM2.5+Concentrations.pdf
  [WHO]   WHO global air quality guidelines 2021: PM2.5 24-hour guideline = 15 ug/m3
  [TEAM]  assumptions of our team, NOT taken from any document
The 1..100 score and all multipliers are our own design. It is not a medical indicator.
"""
from pydantic import BaseModel, Field

# ---------- 1. PM2.5 -> base score ----------
# PM2.5 edges are EPA breakpoints; the score numbers are [TEAM].
ANCHORS = [(0.0, 1), (9.0, 20), (35.4, 40), (55.4, 60), (125.4, 80), (225.4, 95), (325.4, 100)]
WHO_24H = 15.0

# ---------- 2. sensitivity ----------
SENSITIVE_FACTOR = 55.5 / 35.5   # [TEAM] derived from EPA breakpoints
MULTI_FACTOR = 1.25              # [TEAM]
SURGERY_FACTOR = 1.25            # [TEAM]

LEVELS = [(20, "Low"), (40, "Moderate"), (60, "Elevated"), (80, "High"), (100, "Very high")]


def base_score(pm25: float) -> float:
    pm25 = max(pm25, 0.0)
    for (x0, y0), (x1, y1) in zip(ANCHORS, ANCHORS[1:]):
        if pm25 <= x1:
            return y0 + (y1 - y0) * (pm25 - x0) / (x1 - x0)
    return 100.0


def level_name(score: float) -> str:
    for upper, name in LEVELS:
        if score <= upper:
            return name
    return LEVELS[-1][1]


class Profile(BaseModel):
    age: int = Field(ge=0, le=120, description="age in years")
    pregnant: bool = False
    heart_disease: bool = Field(False, description="cardiovascular disease")
    lung_disease: bool = Field(False, description="asthma, COPD or other chronic lung disease")
    recent_surgery: bool = Field(False, description="surgery in the last 3 months")
    takes_medication: bool = Field(False, description="takes regular prescribed medicines")
    outdoor_activity: bool = Field(False, description="plans to exercise or work outdoors today")


class AdviceItem(BaseModel):
    text: str
    source: str


class RiskResult(BaseModel):
    pm25_forecast: float
    base_score: int = Field(description="score for a healthy adult")
    score: int = Field(description="personal score, 1-100")
    level: str
    exceeds_who_24h_guideline: bool
    reasons: list[str] = Field(description="why the score is higher than the base score")
    advice: list[AdviceItem]
    disclaimer: str


def sensitivity(p: Profile):
    """Returns (factor, health_groups, reasons)."""
    groups = []
    if p.age < 18:
        groups.append("ребёнок или подросток")
    if p.age >= 65:                       # "пожилые" [МЗ РК, EPA]; порог 65 лет [TEAM]
        groups.append("возраст 65+")
    if p.pregnant:
        groups.append("беременность")
    if p.heart_disease:
        groups.append("болезни сердца и сосудов")
    if p.lung_disease:
        groups.append("болезни лёгких")

    factor, reasons = 1.0, []
    if groups or p.outdoor_activity:
        factor *= SENSITIVE_FACTOR
        names = groups + (["активность на улице"] if p.outdoor_activity else [])
        reasons.append("Группа риска: " + ", ".join(names))
    if len(groups) >= 2:
        factor *= MULTI_FACTOR
        reasons.append("Несколько факторов риска одновременно [допущение команды]")
    if p.recent_surgery:
        factor *= SURGERY_FACTOR
        reasons.append("Восстановление после операции [допущение команды]")
    return factor, groups, reasons


def _advice(level: str, p: Profile, groups: list, pm25: float) -> list:
    out = []

    def add(text, source):
        out.append(AdviceItem(text=text, source=source))

    bad = level in ("Elevated", "High", "Very high")
    severe = level in ("High", "Very high")
    child = p.age < 18
    old = p.age >= 65

    # --- everyone ---
    if level == "Low":
        add("Хороший день для активности на улице.", "EPA")
    elif level == "Moderate":
        add("Можно быть на улице как обычно. Если вы особенно чувствительны и появились кашель или одышка, "
            "сделайте нагрузку короче и легче.", "EPA")
    elif level == "Elevated":
        add("Сократите время на улице, особенно у автотрасс и других источников загрязнения.", "KGM")
        add("Делайте нагрузку на улице короче и легче, чаще отдыхайте.", "EPA")
    elif level == "High":
        add("Сократите время на улице, особенно у автотрасс и других источников загрязнения.", "KGM")
        add("Не занимайтесь спортом на улице, перенесите тренировку в помещение.", "МЗ РК, KGM")
    else:
        add("Не выходите на улицу без необходимости.", "МЗ РК")
        add("Откажитесь от физической активности на улице.", "EPA, МЗ РК")

    # --- indoors and mask ---
    if severe:
        add("Закройте окна и двери. Если есть очиститель воздуха или кондиционер с фильтром, включите его.", "МЗ РК")
        add("Дома не курите, не зажигайте свечи и по возможности не жарьте еду.", "МЗ РК")
        add("Если нужно выйти, наденьте маску, она должна плотно прилегать.", "МЗ РК")

    # --- children ---
    if child and bad:
        add("Детям не стоит долго гулять и играть в подвижные игры на улице, лучше занятия дома.", "МЗ РК, KGM")
    if child and level != "Low":
        add("Следите за дыханием, кашлем и вялостью ребёнка. Если становится хуже, обратитесь к врачу.", "МЗ РК")

    # --- pregnancy ---
    if p.pregnant and bad:
        add("Вредные вещества могут проникать через плаценту: не выходите на улицу без нужды "
            "и откажитесь от долгих прогулок.", "МЗ РК, KGM")
        add("Проветривайте помещение только тогда, когда воздух чистый.", "МЗ РК")

    # --- elderly ---
    if old and level != "Low":
        add("При одышке, изменении давления или головокружении вызовите врача.", "МЗ РК")
        add("Избегайте стресса.", "МЗ РК")

    # --- heart and lungs ---
    if (p.heart_disease or p.lung_disease) and level != "Low":
        add("Берите с собой на улицу назначенные врачом лекарства.", "KGM")
    if (p.takes_medication or old) and level != "Low":
        add("Принимайте назначенные лекарства регулярно, как велел врач.", "МЗ РК")
    if p.heart_disease and level != "Low":
        add("Сердцебиение, одышка или необычная усталость могут быть признаком серьёзной проблемы: "
            "свяжитесь с врачом.", "EPA")
    if p.lung_disease and level != "Low":
        add("Если у вас астма, следуйте своему плану действий и держите под рукой препарат быстрой помощи.", "EPA")
    if (p.heart_disease or p.lung_disease or old or p.pregnant or child) and level != "Low":
        add("В экстренном случае звоните 103 или 112.", "экстренные службы РК")

    # --- other ---
    if p.recent_surgery:
        add("Спросите у врача, сколько времени вам можно быть на улице при грязном воздухе.", "TEAM")
    if p.outdoor_activity and bad:
        add("Вы планируете активность на улице: лучше перенесите её в помещение или на другое время.", "EPA")
    if pm25 > WHO_24H:
        add(f"Прогноз ({pm25:.0f} мкг/м³) выше суточной нормы ВОЗ ({WHO_24H:.0f} мкг/м³).", "WHO")
    return out


DISCLAIMER = ("Это информация, а не медицинская консультация. Сервис не заменяет врача. "
              "Введённые данные используются только для расчёта и не сохраняются.")


def assess(pm25_forecast: float, p: Profile) -> RiskResult:
    factor, groups, reasons = sensitivity(p)
    base = base_score(pm25_forecast)
    score = base_score(pm25_forecast * factor)
    level = level_name(score)
    return RiskResult(
        pm25_forecast=round(pm25_forecast, 1), base_score=round(base), score=round(score), level=level,
        exceeds_who_24h_guideline=pm25_forecast > WHO_24H, reasons=reasons,
        advice=_advice(level, p, groups, pm25_forecast), disclaimer=DISCLAIMER)
