"""Personal health risk (score 1-100). Pure Python, no web framework.

RULE-BASED part: there is no patient data, so nothing here is a medical indicator.
How the score is built:
  1. base score from the forecast PM2.5 (aqi.py)
  2. people in groups that public guidance calls sensitive are affected as if the air were worse:
     their PM2.5 is multiplied by SENSITIVE_FACTOR (= 55.5 / 35.5, the step between the EPA categories
     "Unhealthy for sensitive groups" and "Unhealthy"), and the score is read again from the same curve
  3. several groups together and a recent operation add MULTI_FACTOR and SURGERY_FACTOR
The factors are design assumptions of the team [TEAM], not clinical values.
"""
from dataclasses import dataclass
from typing import Optional

from .aqi import WHO_24H, base_score, category_id, level_id, level_index

SENSITIVE_FACTOR = 55.5 / 35.5   # [TEAM] derived from the EPA breakpoints
MULTI_FACTOR = 1.25              # [TEAM] two or more risk groups at once
SURGERY_FACTOR = 1.25            # [TEAM] recovery after an operation

FEELINGS = ("fine", "worried", "stressed")


@dataclass(frozen=True)
class Profile:
    age: int = 30
    pregnant: bool = False
    heart_disease: bool = False        # cardiovascular disease, including high blood pressure
    lung_disease: bool = False         # asthma, COPD or other chronic lung disease
    diabetes: bool = False
    allergies: bool = False            # allergic diseases
    recent_surgery: bool = False       # operation in the last 3 months
    takes_medication: bool = False     # regular prescribed medicines
    outdoor_activity: bool = False     # plans to exercise or work outdoors today
    with_children: bool = False        # looks after children (only changes the wellbeing text)
    feeling: Optional[str] = None      # optional: "fine", "worried" or "stressed" (only changes the wellbeing text)

    def __post_init__(self):
        if not isinstance(self.age, int) or isinstance(self.age, bool) or not 0 <= self.age <= 120:
            raise ValueError("age must be a whole number between 0 and 120")
        if self.feeling is not None and self.feeling not in FEELINGS:
            raise ValueError(f"feeling must be one of {FEELINGS} or None")


def groups_of(p: Profile) -> list:
    """Ids of the sensitive groups the person belongs to (order is stable)."""
    g = []
    if p.age < 18:
        g.append("child")
    if p.age >= 65:                       # threshold 65 is a team choice [TEAM]
        g.append("older")
    if p.pregnant:
        g.append("pregnant")
    if p.heart_disease:
        g.append("heart")
    if p.lung_disease:
        g.append("lung")
    if p.diabetes:
        g.append("diabetes")
    if p.allergies:
        g.append("allergies")
    return g


@dataclass(frozen=True)
class RiskCore:
    pm25: float
    category: str
    base: float
    score: float
    level: str
    level_index: int
    who_ratio: float
    exceeds_who: bool
    groups: tuple
    multi: bool
    surgery: bool
    outdoor: bool
    factor: float


def assess(pm25_forecast: float, p: Profile) -> RiskCore:
    pm25 = max(float(pm25_forecast), 0.0)
    groups = groups_of(p)
    factor = 1.0
    if groups or p.outdoor_activity:
        factor *= SENSITIVE_FACTOR
    multi = len(groups) >= 2
    if multi:
        factor *= MULTI_FACTOR
    if p.recent_surgery:
        factor *= SURGERY_FACTOR
    base = base_score(pm25)
    score = base_score(pm25 * factor)
    return RiskCore(
        pm25=round(pm25, 1), category=category_id(pm25), base=round(base, 1), score=round(score, 1),
        level=level_id(score), level_index=level_index(score), who_ratio=round(pm25 / WHO_24H, 1),
        exceeds_who=pm25 > WHO_24H, groups=tuple(groups), multi=multi, surgery=p.recent_surgery,
        outdoor=p.outdoor_activity, factor=round(factor, 2))
