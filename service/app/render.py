"""Turns a risk calculation into the JSON the API returns (texts in one language)."""
from . import advice as advice_mod
from . import personas as personas_mod
from . import wellbeing as wellbeing_mod
from .aqi import CATEGORY_IDS
from .i18n import t
from .refs import CHECKED, describe
from .risk import Profile, RiskCore, assess


def reasons(core: RiskCore, lang: str) -> list:
    out = []
    if core.groups:
        names = ", ".join(t(f"group.{g}", lang) for g in core.groups)
        out.append(t("reason.groups", lang, groups=names))
    if core.outdoor:
        out.append(t("reason.outdoor", lang))
    if core.multi:
        out.append(t("reason.multi", lang))
    if core.surgery:
        out.append(t("reason.surgery", lang))
    if not out:
        out.append(t("reason.same", lang))
    else:
        out.append(t("reason.assumption", lang))
    return out


def personal_blocks(core: RiskCore, adv: list, lang: str) -> list:
    """One block per selected condition, also when there is nothing extra to do today."""
    out = []
    for g in list(core.groups) + (["surgery"] if core.surgery else []):
        name = t("ui.surgery" if g == "surgery" else f"group.{g}", lang)
        items = [a for a in adv if a["group"] == g]
        out.append({"group": g, "title": name[:1].upper() + name[1:], "items": items,
                    "note": None if items else t("ui.personal_none", lang)})
    return out


def collect_sources(blocks_of_items) -> list:
    seen = []
    for items in blocks_of_items:
        for it in items:
            for s in it["sources"]:
                if s not in seen:
                    seen.append(s)
    return seen


def risk_payload(pm25_forecast: float, profile: Profile, lang: str) -> dict:
    core = assess(pm25_forecast, profile)
    adv = advice_mod.render(core, profile, lang)
    wb = wellbeing_mod.build(core, profile, lang)
    item_lists = [adv] + ([b["items"] for b in wb["blocks"]] if wb else [])
    ids = collect_sources(item_lists)
    return {
        "pm25_forecast": core.pm25,
        "category": core.category,
        "category_name": t(f"cat.{core.category}", lang),
        "base_score": core.base,
        "score": core.score,
        "level": core.level,
        "level_index": core.level_index,
        "level_name": t(f"level.{core.level}", lang),
        "who_ratio": core.who_ratio,
        "exceeds_who": core.exceeds_who,
        "reasons": reasons(core, lang),
        "advice": adv,
        "personal": personal_blocks(core, adv, lang),
        "wellbeing": wb,
        "sources": describe(ids, lang),
        "sources_checked": CHECKED,
        "disclaimer": t("disclaimer", lang),
    }


def compare_payload(pm25_forecast: float, lang: str) -> list:
    """The same forecast for several example people: score, level and the most relevant advice."""
    out = []
    for pid, profile in personas_mod.PERSONAS:
        core = assess(pm25_forecast, profile)
        chosen = advice_mod.select(core, profile)
        rank = {rid: i for i, rid in enumerate(personas_mod.SPECIFIC_FIRST)}
        chosen.sort(key=lambda x: rank.get(x[0], len(rank)))          # stable: keeps the original order inside a rank
        top = [{"id": rid, "sources": list(srcs),
                "text": t(f"advice.{rid}", lang, pm25=core.pm25, ratio=core.who_ratio)}
               for rid, srcs in chosen if rid not in ("who_exceed", "daytime_hours", "good_day", "moderate_all")]
        if not top:                                                   # clean air: the general message
            top = [{"id": rid, "sources": list(srcs), "text": t(f"advice.{rid}", lang, pm25=core.pm25, ratio=core.who_ratio)}
                   for rid, srcs in chosen][:1]
        out.append({
            "id": pid,
            "name": t(f"persona.{pid}.name", lang),
            "about": t(f"persona.{pid}.about", lang),
            "score": core.score,
            "level": core.level,
            "level_name": t(f"level.{core.level}", lang),
            "advice": top[:personas_mod.CARD_ADVICE],
        })
    return out
