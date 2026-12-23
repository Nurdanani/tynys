"""Scenario tests: typical people on typical days, with the result we expect.
They are also the evidence for the report that the advice system behaves sensibly (see docs/SCENARIOS.md)."""
import re

from app import advice, wellbeing
from app.config import LANGS
from app.i18n import S
from app.render import compare_payload, risk_payload
from app.risk import Profile, assess

SCENARIOS = [
    # name, pm25, profile, expected level, advice that must be there, advice that must not be there
    ("S1 healthy adult, clean air", 5, Profile(age=30), "low", {"good_day"}, {"no_outdoor_sport", "windows_closed", "emergency"}),
    ("S2 healthy adult, polluted air", 60, Profile(age=30), "high",
     {"no_outdoor_sport", "windows_closed", "indoor_air", "no_indoor_sources", "who_exceed"},
     {"child_stay_in", "pregnant_stay_in", "chronic_bp", "emergency", "stay_in_very_high"}),
    ("S3 older person with heart disease on medicines, moderate air", 40, Profile(age=72, heart_disease=True, takes_medication=True), "high",
     {"older_limit", "chronic_bp", "chronic_meds", "no_self_change", "heart_symptoms", "emergency"}, {"child_stay_in"}),
    ("S4 pregnant woman, unhealthy-for-sensitive air", 45, Profile(age=28, pregnant=True), "high",
     {"pregnant_stay_in", "emergency", "first_signs_help"}, {"child_stay_in", "chronic_bp"}),
    ("S5 schoolchild who plays outside", 30, Profile(age=12, outdoor_activity=True), "elevated",
     {"child_no_long_walks", "outdoor_plan", "limit_exertion"}, {"child_stay_in", "fluids"}),
    ("S6 adult with asthma who runs outside", 80, Profile(age=40, lung_disease=True, outdoor_activity=True), "high",
     {"asthma_plan", "chronic_meds", "outdoor_plan", "emergency"}, {"heart_symptoms", "child_stay_in"}),
    ("S7 person after an operation on medicines", 55, Profile(age=50, recent_surgery=True, takes_medication=True), "high",
     {"surgery_doctor", "no_self_change", "emergency"}, {"heart_symptoms", "asthma_plan"}),
    ("S8 older person with heart and lung disease, very heavy pollution", 300, Profile(age=70, heart_disease=True, lung_disease=True), "very_high",
     {"stay_in_very_high", "mask", "car", "heart_symptoms", "asthma_plan", "emergency"}, {"good_day"}),
]

DOSE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:mg|мг|ml|мл|мкг|mcg|tablet|таблет)\b(?!\s*/)", re.I)   # "15 мкг/м3" is air concentration, not a dose


def ids(pm, profile):
    return {a for a, _ in advice.select(assess(pm, profile), profile)}


def test_scenarios_have_the_expected_level_and_advice():
    for name, pm, p, level, must, must_not in SCENARIOS:
        c = assess(pm, p)
        got = ids(pm, p)
        assert c.level == level, (name, c.level, c.score)
        assert must <= got, (name, sorted(must - got))
        assert not (must_not & got), (name, sorted(must_not & got))


def test_same_air_different_people():
    """The same forecast must give a higher score to people in sensitive groups (the point of personalisation)."""
    for pm in (20, 40, 60, 90):
        scores = {pid: c["score"] for pid, c in ((x["id"], x) for x in compare_payload(pm, "en"))}
        assert scores["healthy"] <= min(scores[k] for k in ("child", "pregnant", "older_heart", "asthma")), (pm, scores)
        assert scores["older_heart"] >= scores["pregnant"], (pm, scores)


def test_clean_air_is_clean_for_everyone():
    for x in compare_payload(3, "en"):
        assert x["level"] == "low", x


def test_stressed_person_gets_support_first_even_on_a_clean_day():
    p = Profile(age=30, feeling="stressed")
    w = wellbeing.build(assess(4, p), p, "en")
    assert w and w["note"] and w["blocks"][0]["id"] == "help"
    healthy = Profile(age=30)
    assert wellbeing.build(assess(4, healthy), healthy, "en") is None


def test_safety_rules_hold_in_every_language_and_scenario():
    ok_numbers = {"103", "112"}
    for name, pm, p, *_ in SCENARIOS:
        for lang in LANGS:
            r = risk_payload(pm, p, lang)
            texts = [a["text"] for a in r["advice"]]
            if r["wellbeing"]:
                texts += [i["text"] for b in r["wellbeing"]["blocks"] for i in b["items"]]
            joined = " ".join(texts)
            assert not DOSE.search(joined), (name, lang)                       # no doses, ever
            no_pm = " ".join(a["text"] for a in r["advice"] if a["id"] != "who_exceed")   # that text contains the forecast value
            if r["wellbeing"]:
                no_pm += " " + " ".join(i["text"] for b in r["wellbeing"]["blocks"] for i in b["items"])
            for num in re.findall(r"\b\d{3}\b", no_pm):
                assert num in ok_numbers, (name, lang, num)                           # the only 3-digit numbers are the emergency numbers
            assert r["disclaimer"] and r["sources"], (name, lang)
            if r["level_index"] >= 3 and (assess(pm, p).groups or p.recent_surgery):
                assert "112" in joined, (name, lang)                            # emergency number for people at risk
    # no text suggests increasing or changing a dose
    for key, tup in S.items():
        for lang_i, text in enumerate(tup):
            assert "increase the dose" not in text.lower(), key


def test_no_diagnosis_wording():
    banned = ["you have been diagnosed", "diagnosis", "у вас диагноз", "диагноз:"]
    for key, tup in S.items():
        if key.startswith(("advice.", "wb.")):
            assert not any(b in tup[0].lower() for b in banned), key
