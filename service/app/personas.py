"""Five example people for the screen "One air, different people".
Same forecast, different scores and advice. Names and descriptions are in i18n.py (persona.<id>.*)."""
from .risk import Profile

PERSONAS = [
    ("healthy",     Profile(age=30)),
    ("child",       Profile(age=12, outdoor_activity=True)),
    ("pregnant",    Profile(age=28, pregnant=True)),
    ("older_heart", Profile(age=72, heart_disease=True, takes_medication=True)),
    ("asthma",      Profile(age=40, lung_disease=True, outdoor_activity=True)),
]

# advice that says something about the person comes first on the small cards
SPECIFIC_FIRST = [
    "child_stay_in", "child_no_long_walks", "pregnant_stay_in", "pregnant_no_long_walks", "older_limit",
    "asthma_plan", "heart_symptoms", "lung_watch", "heart_watch", "diabetes_care", "allergy_care",
    "chronic_meds", "chronic_bp", "outdoor_plan", "surgery_doctor",
    "no_outdoor_sport", "stay_in_very_high", "limit_exertion", "limit_time_outdoors", "mask", "windows_closed",
]
CARD_ADVICE = 3
PERSONA_IDS = [pid for pid, _ in PERSONAS]
