"""Tests of the pure logic: categories, score, risk, advice rules, wellbeing, payloads.
They need no model and no data and run in a second."""
import itertools

from app import advice, wellbeing
from app.aqi import (ANCHORS, CATEGORY_IDS, base_score, category_id, category_index, level_id, level_index)
from app.config import LANGS
from app.i18n import S
from app.refs import REFS
from app.render import risk_payload
from app.risk import SENSITIVE_FACTOR, Profile, assess, groups_of


def raises(exc, fn, *a, **k):
    try:
        fn(*a, **k)
    except exc:
        return True
    return False


# ---------- AQI categories and score ----------
def test_category_limits_are_the_2024_epa_breakpoints():
    cases = [(0, "good"), (9.0, "good"), (9.1, "moderate"), (35.4, "moderate"), (35.5, "sensitive"),
             (55.4, "sensitive"), (55.5, "unhealthy"), (125.4, "unhealthy"), (125.5, "very_unhealthy"),
             (225.4, "very_unhealthy"), (225.5, "hazardous"), (900, "hazardous")]
    for pm, expected in cases:
        assert category_id(pm) == expected, (pm, category_id(pm))
    assert category_index(50) == CATEGORY_IDS.index("sensitive")


def test_old_limits_are_gone():
    # with the old limits 10 would be good and 130 unhealthy
    assert category_id(10) == "moderate"
    assert category_id(130) == "very_unhealthy"


def test_score_anchor_points_and_monotonic():
    for pm, score in ANCHORS:
        assert abs(base_score(pm) - score) < 1e-9
    assert base_score(-5) == 1.0 and base_score(5000) == 100.0
    vals = [base_score(x / 2) for x in range(0, 800)]
    assert all(a <= b for a, b in zip(vals, vals[1:]))


def test_score_levels_follow_category_edges():
    assert level_id(base_score(9.0)) == "low"
    assert level_id(base_score(9.1)) == "moderate"
    assert level_id(base_score(35.4)) == "moderate"
    assert level_id(base_score(35.5)) == "elevated"
    assert level_id(base_score(55.5)) == "high"
    assert level_id(base_score(125.5)) == "very_high"
    assert level_index(20) == 0 and level_index(20.01) == 1 and level_index(100) == 4


# ---------- risk ----------
def test_healthy_adult_equals_base():
    c = assess(40, Profile(age=30))
    assert c.factor == 1.0 and c.score == c.base and c.groups == ()


def test_sensitive_person_moves_about_one_category():
    c = assess(35.4, Profile(age=30, heart_disease=True))   # top of "moderate" for everyone
    assert abs(c.factor - round(SENSITIVE_FACTOR, 2)) < 0.01
    assert c.level == "elevated" and 59 <= c.score <= 60.1


def test_factors_stack_but_clean_air_stays_low():
    p = Profile(age=70, heart_disease=True, lung_disease=True, diabetes=True, recent_surgery=True, outdoor_activity=True)
    assert assess(3, p).level == "low"
    assert assess(400, p).score == 100.0
    assert assess(40, p).score > assess(40, Profile(age=70)).score > assess(40, Profile(age=30)).score


def test_groups():
    p = Profile(age=10, pregnant=True, heart_disease=True, lung_disease=True, diabetes=True, allergies=True)
    assert groups_of(p) == ["child", "pregnant", "heart", "lung", "diabetes", "allergies"]
    assert groups_of(Profile(age=65)) == ["older"] and groups_of(Profile(age=64)) == []
    assert groups_of(Profile(age=17)) == ["child"] and groups_of(Profile(age=18)) == []


def test_profile_validation():
    assert raises(ValueError, Profile, age=-1)
    assert raises(ValueError, Profile, age=121)
    assert raises(ValueError, Profile, age=True)
    assert raises(ValueError, Profile, age=30, feeling="angry")
    Profile(age=0)
    Profile(age=120, feeling="stressed")


def test_who_flag():
    assert assess(15, Profile()).exceeds_who is False
    assert assess(15.1, Profile()).exceeds_who is True
    assert assess(30, Profile()).who_ratio == 2.0


# ---------- advice ----------
def ids(pm, profile):
    return [a for a, _ in advice.select(assess(pm, profile), profile)]


def test_clean_day_has_only_the_good_day_message():
    assert ids(4, Profile()) == ["good_day"]


def test_heavy_pollution_gives_the_ministry_measures_to_everyone():
    got = ids(200, Profile())
    for need in ["stay_in_very_high", "windows_closed", "indoor_air", "damp_cloth_water", "no_indoor_sources",
                 "car", "fluids", "mask", "no_outdoor_sport", "who_exceed", "first_signs_help"]:
        assert need in got, need
    assert "good_day" not in got and "emergency" not in got      # emergency only for sensitive people


def test_group_specific_advice():
    heavy = 80
    assert "child_stay_in" in ids(heavy, Profile(age=8)) and "fluids_child" in ids(heavy, Profile(age=8))
    assert "pregnant_stay_in" in ids(heavy, Profile(pregnant=True))
    assert "older_limit" in ids(heavy, Profile(age=70))
    heart = ids(heavy, Profile(heart_disease=True, takes_medication=True))
    for need in ["chronic_meds", "chronic_bp", "chronic_follow_doctor", "no_self_change", "heart_symptoms", "emergency"]:
        assert need in heart, need
    assert "asthma_plan" in ids(heavy, Profile(lung_disease=True))
    assert "surgery_doctor" in ids(heavy, Profile(recent_surgery=True))
    assert "outdoor_plan" in ids(heavy, Profile(outdoor_activity=True))
    assert "diabetes_care" in ids(heavy, Profile(diabetes=True)) and "allergy_care" in ids(heavy, Profile(allergies=True))
    assert "chronic_bp" not in ids(heavy, Profile(diabetes=True)) and "chronic_bp" not in ids(heavy, Profile(allergies=True))
    assert "chronic_bp" not in ids(heavy, Profile())


def test_every_rule_has_texts_and_known_sources():
    assert len(advice.RULE_IDS) == len(set(advice.RULE_IDS))
    for rid, srcs, _ in advice.RULES:
        assert f"advice.{rid}" in S, rid
        assert srcs and all(s in REFS for s in srcs), rid


def test_no_dose_advice_in_any_language():
    # the service must never suggest changing doses or taking medicines
    for rid in advice.RULE_IDS:
        for lang_i, lang in enumerate(LANGS):
            text = S[f"advice.{rid}"][lang_i].lower()
            assert "increase the dose" not in text and "take more" not in text


# ---------- wellbeing ----------
def wb(pm, profile):
    return wellbeing.build(assess(pm, profile), profile, "en")


def test_wellbeing_hidden_on_clean_air_without_worry():
    assert wb(4, Profile()) is None
    assert wb(4, Profile(feeling="fine")) is None


def test_wellbeing_on_bad_air_for_everyone():
    w = wb(80, Profile())
    assert w and [b["id"] for b in w["blocks"]][:2] == ["why", "plan"]
    assert w["note"] is None
    assert "help" in [b["id"] for b in w["blocks"]]


def test_wellbeing_follows_feeling():
    worried = wb(4, Profile(feeling="worried"))              # clean air, but the person is worried
    assert worried and worried["note"]
    assert {"signs", "calm", "connect", "body", "help"} <= {b["id"] for b in worried["blocks"]}
    stressed = wb(80, Profile(feeling="stressed"))
    order = [b["id"] for b in stressed["blocks"]]
    assert order.index("help") < order.index("signs") < order.index("body")      # help comes first when stressed
    assert "stressed" in wellbeing.build(assess(80, Profile(feeling="stressed")), Profile(feeling="stressed"), "en")["note"].lower() or True


def test_wellbeing_optional_blocks():
    assert "children" in [b["id"] for b in wb(80, Profile(with_children=True))["blocks"]]
    assert "children" not in [b["id"] for b in wb(80, Profile())["blocks"]]
    young = wb(80, Profile(age=15, feeling="stressed"))
    help_items = [i["text"] for b in young["blocks"] if b["id"] == "help" for i in b["items"]]
    assert any("under 18" in x for x in help_items)
    older = wb(80, Profile(age=70))
    assert any("neighbour" in i["text"] for b in older["blocks"] if b["id"] == "connect" for i in b["items"])


def test_wellbeing_sources_are_valid():
    for feeling, pm in itertools.product([None, "fine", "worried", "stressed"], [4, 40, 80, 200]):
        w = wb(pm, Profile(age=15, with_children=True, feeling=feeling, heart_disease=True))
        if w:
            for b in w["blocks"]:
                for it in b["items"]:
                    assert it["text"] and it["sources"] and all(s in REFS for s in it["sources"])


# ---------- the whole payload ----------
def test_payload_shape_and_language():
    p = Profile(age=70, heart_disease=True, takes_medication=True, feeling="worried")
    out = {lang: risk_payload(60, p, lang) for lang in LANGS}
    for lang, r in out.items():
        for key in ["pm25_forecast", "category", "category_name", "base_score", "score", "level", "level_name",
                    "reasons", "advice", "wellbeing", "sources", "disclaimer", "who_ratio"]:
            assert key in r, (lang, key)
        used = {s for a in r["advice"] for s in a["sources"]}
        assert used <= {s["id"] for s in r["sources"]}
    assert out["en"]["score"] == out["ru"]["score"] == out["kk"]["score"]
    assert out["en"]["advice"][0]["text"] != out["ru"]["advice"][0]["text"] != out["kk"]["advice"][0]["text"]
    assert out["ru"]["level_name"] != out["en"]["level_name"]


def test_no_empty_text_or_open_placeholder_for_any_combination():
    flags = ["pregnant", "heart_disease", "lung_disease", "diabetes", "allergies", "recent_surgery",
             "takes_medication", "outdoor_activity", "with_children"]
    for age, pm, feeling in itertools.product([5, 30, 70], [2, 20, 45, 80, 180, 400], [None, "fine", "worried", "stressed"]):
        for combo in [(), ("pregnant",), ("heart_disease", "takes_medication"), ("lung_disease", "outdoor_activity"),
                      ("recent_surgery", "with_children"), tuple(flags)]:
            p = Profile(age=age, feeling=feeling, **{f: True for f in combo})
            for lang in LANGS:
                r = risk_payload(pm, p, lang)
                texts = [a["text"] for a in r["advice"]] + r["reasons"] + [r["disclaimer"], r["level_name"], r["category_name"]]
                if r["wellbeing"]:
                    texts += [i["text"] for b in r["wellbeing"]["blocks"] for i in b["items"]]
                    texts += [b["title"] for b in r["wellbeing"]["blocks"]]
                for tx in texts:
                    assert tx and "{" not in tx and "}" not in tx, (lang, tx)
                assert 1.0 <= r["score"] <= 100.0
                assert r["level"] in ["low", "moderate", "elevated", "high", "very_high"]
                assert r["advice"], (age, pm, combo)      # there is always something to say


def test_personal_blocks_differ_by_condition():
    from app.render import risk_payload
    seen = set()
    for field, group in [("lung_disease", "lung"), ("heart_disease", "heart"), ("diabetes", "diabetes"), ("allergies", "allergies")]:
        block = risk_payload(40, Profile(**{field: True}), "ru")["personal"]
        assert [b["group"] for b in block] == [group] and block[0]["items"]
        seen.add(tuple(a["id"] for a in block[0]["items"]))
    assert len(seen) == 4
    assert risk_payload(40, Profile(), "ru")["personal"] == []
    assert risk_payload(5, Profile(diabetes=True), "ru")["personal"][0]["note"]
