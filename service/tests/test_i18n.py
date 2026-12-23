"""Texts: every key exists in en, ru and kk, with the same placeholders."""
import re
from pathlib import Path

from app.config import LANGS
from app.i18n import S, t, ui_strings
from app.refs import REFS

CYR = re.compile("[А-Яа-яЁёӘәҒғҚқҢңӨөҰұҮүҺһІі]")
PH = re.compile(r"\{(\w+)\}")


def test_three_languages_for_every_key():
    for key, tup in S.items():
        assert len(tup) == len(LANGS) == 3, key
        assert all(isinstance(x, str) and x.strip() for x in tup), key


def test_same_placeholders_in_all_languages():
    for key, tup in S.items():
        sets = [set(PH.findall(x)) for x in tup]
        assert sets[0] == sets[1] == sets[2], (key, sets)


def test_scripts_and_translations_differ():
    for key, (en, ru, kk) in S.items():
        assert not CYR.search(en), key                   # English text has no Cyrillic
        assert CYR.search(ru) and CYR.search(kk), key    # ru and kk are Cyrillic
        if len(en) > 12:
            assert ru != kk, key                         # Kazakh was not copied from Russian


def test_kazakh_uses_kazakh_letters():
    kazakh_only = re.compile("[ӘәҒғҚқҢңӨөҰұҮүҺһІі]")
    with_letters = sum(1 for k, (_, _, kk) in S.items() if len(kk) > 30 and kazakh_only.search(kk))
    long_ones = sum(1 for k, (_, _, kk) in S.items() if len(kk) > 30)
    assert with_letters / long_ones > 0.9


def test_t_and_ui_strings():
    assert t("level.high", "ru") == "Высокий"
    assert t("advice.who_exceed", "en", pm25=40.0, ratio=2.7).startswith("The forecast PM2.5 is 40.0")
    assert t("level.high", "xx") == "High"                 # unknown language falls back to English
    for lang in LANGS:
        ui = ui_strings(lang)
        assert "ui.btn" in ui and "level.very_high" in ui and "cat.hazardous" in ui and "advice.good_day" not in ui


def test_page_uses_only_existing_keys():
    html = (Path(__file__).resolve().parents[1] / "app" / "map.html").read_text(encoding="utf-8")
    used = set(re.findall(r'data-i18n="([^"]+)"', html)) | set(re.findall(r'I18N\["([^"]+)"\]', html))
    assert used and used <= set(S), sorted(used - set(S))
    ui = set(ui_strings("en"))
    assert used <= ui, sorted(used - ui)                   # the page can only get keys that /i18n/{lang} returns


def test_sources_registry():
    for sid, r in REFS.items():
        assert set(r["name"]) == set(LANGS), sid
        assert r["url"] is None or r["url"].startswith("https://"), sid
        assert r["checked"]
    assert REFS["TEAM"]["url"] is None and REFS["DATA"]["url"] is None
