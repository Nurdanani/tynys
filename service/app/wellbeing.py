"""Psychological wellbeing section. Pure Python.

Built from two documents that were opened and read for this project:
  EPA_STRESS  US EPA factsheet "Coping with the Stress of Wildfire Smoke" (2023)
  AHS         Alberta Health Services "Wildfire Smoke and Your Mental Health"
Both are written for smoke from fires; the same mechanisms (limited outdoor life, isolation,
broken routines) apply to long periods of polluted air, which we say openly in the sources list.
The forecast is used to make the advice practical ("plan ahead").
"""
from .i18n import t
from .risk import Profile, RiskCore

# block id -> list of (text key, source ids, condition(core, profile))
_always = lambda c, p: True

BLOCKS = {
    "why": [
        ("wb.why.1", ["EPA_STRESS"], _always),
        ("wb.why.2", ["AHS"], _always),
        ("wb.why.3", ["AHS"], _always),
    ],
    "signs": [(f"wb.sign.{i}", ["EPA_STRESS"], _always) for i in range(1, 9)],
    "plan": [
        ("wb.plan.1", ["EPA_STRESS"], _always),
        ("wb.plan.2", ["DATA", "TEAM"], _always),
        ("wb.plan.3", ["EPA_STRESS", "AHS"], _always),
        ("wb.plan.4", ["TEAM"], _always),
    ],
    "body": [
        ("wb.body.1", ["EPA_STRESS", "AHS"], _always),
        ("wb.body.2", ["AHS", "EPA_STRESS"], _always),
    ],
    "connect": [
        ("wb.connect.1", ["EPA_STRESS", "AHS"], _always),
        ("wb.connect.2", ["AHS"], _always),
        ("wb.connect.older", ["AHS"], lambda c, p: "older" in c.groups),
    ],
    "calm": [
        ("wb.calm.1", ["AHS"], _always),
        ("wb.calm.2", ["AHS"], _always),
        ("wb.calm.3", ["AHS", "TEAM"], _always),
        ("wb.calm.4", ["EPA_STRESS"], _always),
    ],
    "children": [
        ("wb.children.1", ["EPA_STRESS"], _always),
        ("wb.children.2", ["EPA_STRESS"], _always),
        ("wb.children.3", ["EPA_STRESS"], _always),
        ("wb.children.4", ["EPA_STRESS"], _always),
    ],
    "help": [
        ("wb.help.1", ["EPA_STRESS"], _always),
        ("wb.help.2", ["EPA_STRESS"], _always),
        ("wb.help.young", ["EPA_STRESS", "TEAM"], lambda c, p: p.age < 18),
        ("wb.help.3", ["TEAM"], _always),
    ],
}


def _block_ids(core: RiskCore, profile: Profile):
    """Which blocks are shown, in order. None = nothing (clean air and no worry)."""
    L = core.level_index
    f = profile.feeling
    worried, stressed = f == "worried", f == "stressed"
    if L < 2 and not (worried or stressed):
        return None
    ids = []
    if L >= 2:
        ids += ["why", "plan"]
    if stressed:
        ids.append("help")                      # most important first
    if worried or stressed:
        ids.append("signs")
    ids += ["body", "connect"]
    if worried or stressed or L >= 3:
        ids.append("calm")
    if profile.with_children:
        ids.append("children")
    if not stressed:
        ids.append("help")
    return ids


def build(core: RiskCore, profile: Profile, lang: str):
    ids = _block_ids(core, profile)
    if ids is None:
        return None
    blocks = []
    for bid in ids:
        items = [{"text": t(key, lang), "sources": list(srcs)}
                 for key, srcs, cond in BLOCKS[bid] if cond(core, profile)]
        if items:
            blocks.append({"id": bid, "title": t(f"wb.block.{bid}", lang), "items": items})
    note = t(f"wb.note.{profile.feeling}", lang) if profile.feeling in ("worried", "stressed") else None
    return {"title": t("wb.title", lang), "note": note, "blocks": blocks}
