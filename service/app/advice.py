"""Rules that choose which advice a person sees. Pure Python.

Each rule: (id, source ids, condition).  L is the personal risk level index
(0 low, 1 moderate, 2 elevated, 3 high, 4 very high).  Texts live in i18n.py (key advice.<id>).
Source ids are described in refs.py and compared with the original pages in docs/SOURCES.md.
"""
from .i18n import t
from .risk import Profile, RiskCore

CHRONIC = {"heart", "lung", "diabetes", "allergies"}   # the groups named in the ministry's advice for chronic diseases


def _chronic(c, p):
    return bool(CHRONIC & set(c.groups))


def _sensitive(c, p):
    return bool(c.groups) or p.recent_surgery


RULES = [
    ("good_day",               ["EPA_AQI"],           lambda c, p: c.level_index == 0),
    ("moderate_all",           ["TEAM"],              lambda c, p: c.level_index == 1),
    ("who_exceed",             ["WHO"],               lambda c, p: c.exceeds_who),
    ("limit_time_outdoors",    ["KGM"],               lambda c, p: c.level_index >= 2),
    ("limit_exertion",         ["KGM"],               lambda c, p: c.level_index == 2),
    ("no_outdoor_sport",       ["MOH_KZ", "KGM"],     lambda c, p: c.level_index >= 3),
    ("stay_in_very_high",      ["MOH_KZ"],            lambda c, p: c.level_index == 4),
    ("child_no_long_walks",    ["KGM", "EPA_STRESS"], lambda c, p: "child" in c.groups and c.level_index == 2),
    ("child_stay_in",          ["MOH_KZ"],            lambda c, p: "child" in c.groups and c.level_index >= 3),
    ("pregnant_no_long_walks", ["KGM"],               lambda c, p: "pregnant" in c.groups and c.level_index == 2),
    ("pregnant_stay_in",       ["MOH_KZ"],            lambda c, p: "pregnant" in c.groups and c.level_index >= 3),
    ("older_limit",            ["MOH_KZ"],            lambda c, p: "older" in c.groups and c.level_index >= 2),
    ("windows_closed",         ["MOH_KZ", "SEC"],     lambda c, p: c.level_index >= 3),
    ("indoor_air",             ["MOH_KZ", "SEC"],     lambda c, p: c.level_index >= 3),
    ("damp_cloth_water",       ["MOH_KZ", "SEC"],     lambda c, p: c.level_index >= 3),
    ("no_indoor_sources",      ["MOH_KZ"],            lambda c, p: c.level_index >= 3),
    ("car",                    ["MOH_KZ"],            lambda c, p: c.level_index >= 4),
    ("fluids",                 ["MOH_KZ", "TEAM"],    lambda c, p: c.level_index >= 3),
    ("fluids_child",           ["MOH_KZ"],            lambda c, p: c.level_index >= 3 and p.age < 12),
    ("mask",                   ["TEAM"],              lambda c, p: c.level_index >= 4),
    ("daytime_hours",          ["DATA"],              lambda c, p: c.level_index >= 2),
    ("outdoor_plan",           ["KGM", "DATA"],       lambda c, p: p.outdoor_activity and c.level_index >= 2),
    ("chronic_meds",           ["KGM", "MOH_KZ"],     lambda c, p: _chronic(c, p) and c.level_index >= 2),
    ("chronic_bp",             ["MOH_KZ"],            lambda c, p: "heart" in c.groups and c.level_index >= 2),
    ("chronic_follow_doctor",  ["MOH_KZ"],            lambda c, p: (_chronic(c, p) or p.takes_medication) and c.level_index >= 1),
    ("no_self_change",         ["TEAM"],              lambda c, p: p.takes_medication and c.level_index >= 1),
    ("asthma_plan",            ["TEAM"],              lambda c, p: "lung" in c.groups and c.level_index >= 2),
    ("heart_symptoms",         ["TEAM"],              lambda c, p: "heart" in c.groups and c.level_index >= 2),
    ("lung_watch",             ["EPA_PM"],            lambda c, p: "lung" in c.groups and c.level_index >= 1),
    ("heart_watch",            ["EPA_PM", "TEAM"],    lambda c, p: "heart" in c.groups and c.level_index == 1),
    ("diabetes_care",          ["EPA_BROCHURE", "TEAM"], lambda c, p: "diabetes" in c.groups and c.level_index >= 1),
    ("allergy_care",           ["ALLERGY_UK"],        lambda c, p: "allergies" in c.groups and c.level_index >= 1),
    ("surgery_doctor",         ["TEAM"],              lambda c, p: p.recent_surgery and c.level_index >= 2),
    ("first_signs_help",       ["MOH_KZ"],            lambda c, p: c.level_index >= 3 or (c.level_index >= 2 and _sensitive(c, p))),
    ("emergency",              ["TEAM"],              lambda c, p: _sensitive(c, p) and c.level_index >= 3),
]

RULE_IDS = [r[0] for r in RULES]

# Advice written for one condition; the page shows it in that condition's own block, above the general list.
PERSONAL = {
    "lung_watch": "lung", "asthma_plan": "lung",
    "heart_watch": "heart", "heart_symptoms": "heart", "chronic_bp": "heart",
    "diabetes_care": "diabetes", "allergy_care": "allergies",
    "child_no_long_walks": "child", "child_stay_in": "child", "fluids_child": "child",
    "pregnant_no_long_walks": "pregnant", "pregnant_stay_in": "pregnant",
    "older_limit": "older", "surgery_doctor": "surgery",
}


def select(core: RiskCore, profile: Profile) -> list:
    """Ids and source ids of the advice for this person, in display order."""
    return [(rid, srcs) for rid, srcs, cond in RULES if cond(core, profile)]


def render(core: RiskCore, profile: Profile, lang: str) -> list:
    out = []
    for rid, srcs in select(core, profile):
        out.append({"id": rid, "sources": list(srcs), "group": PERSONAL.get(rid),
                    "text": t(f"advice.{rid}", lang, pm25=core.pm25, ratio=core.who_ratio)})
    return out
