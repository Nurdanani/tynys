"""Tests of the helper scripts in tools/ (data bundle, tidy, survey, notebook patch, report tables)."""
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "tools"
sys.path.insert(0, str(TOOLS))

import add_prepared_data_cell                 # noqa: E402
import get_data                               # noqa: E402
import make_data_bundle                       # noqa: E402
import make_report_tables                     # noqa: E402
import summarize_survey                       # noqa: E402
import tidy_repo                              # noqa: E402


def write(root: Path, rel: str, text: str = "x"):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def raises_exit(fn, *a, **k):
    try:
        fn(*a, **k)
    except SystemExit:
        return True
    return False


def test_every_advice_rule_can_fire():
    cov = make_report_tables.coverage_data()
    never = [rid for rid, v in cov.items() if not v["levels"]]
    assert not never, never


def test_report_tables_are_written():
    with tempfile.TemporaryDirectory() as tmp:
        make_report_tables.main(["--out", tmp])
        s = (Path(tmp) / "SCENARIOS.md").read_text(encoding="utf-8")
        c = (Path(tmp) / "COVERAGE.md").read_text(encoding="utf-8")
        assert "S1 healthy adult" in s and "One air, different people" in s
        assert "Rules that never fire: none" in c and "`mask`" in c


def test_data_bundle_roundtrip_and_checks():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src, dst = tmp / "src", tmp / "dst"
        write(src, "data/interim/stations_selected.csv", "sensor_id,name,lat,lon\n1,A,43.2,76.9\n")
        write(src, "data/processed/features_v2.csv.gz", "binary-ish")
        write(src, "models/meta_v2.json", "{}")
        write(src, "models/pm25_regressor_v2.joblib", "model")
        write(src, "data/raw/openaq/1.csv", "must not be bundled")
        zpath = tmp / "bundle.zip"
        make_data_bundle.main(["--root", str(src), "--out", str(zpath)])
        names = zipfile.ZipFile(zpath).namelist()
        assert "MANIFEST.json" in names and "models/meta_v2.json" in names
        assert not any("openaq" in n for n in names)
        digest = hashlib.sha256(zpath.read_bytes()).hexdigest()

        get_data.main([zpath.as_uri(), "--root", str(dst), "--sha256", digest])
        assert (dst / "models/meta_v2.json").read_text() == "{}"
        # existing files are kept unless --force
        (dst / "models/meta_v2.json").write_text("changed")
        get_data.main([zpath.as_uri(), "--root", str(dst)])
        assert (dst / "models/meta_v2.json").read_text() == "changed"
        get_data.main([zpath.as_uri(), "--root", str(dst), "--force"])
        assert (dst / "models/meta_v2.json").read_text() == "{}"
        # wrong checksum is refused
        assert raises_exit(get_data.main, [zpath.as_uri(), "--root", str(tmp / "other"), "--sha256", "0" * 64])
        assert not (tmp / "other").exists()


def test_get_data_refuses_paths_outside_the_project():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        evil = tmp / "evil.zip"
        with zipfile.ZipFile(evil, "w") as z:
            z.writestr("ok.txt", "fine")
            z.writestr("../escaped.txt", "bad")
        root = tmp / "proj"
        assert raises_exit(get_data.main, [evil.as_uri(), "--root", str(root)])
        assert not (tmp / "escaped.txt").exists() and not (root / "ok.txt").exists()   # nothing written at all


def test_tidy_repo_dry_run_and_apply():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for n in tidy_repo.FINAL + ["01_data_collection.ipynb", "02_cleaning_and_features.ipynb", "03_modeling.ipynb"]:
            write(root, f"notebooks/{n}", "{}")
        write(root, ".github/modernize/hook.mjs")
        write(root, "service/app/__pycache__/x.pyc")
        write(root, ".pytest_cache/v")
        tidy_repo.main(["--root", str(root)])                                   # dry run
        assert (root / "notebooks/01_data_collection.ipynb").exists() and (root / ".github/modernize").exists()
        tidy_repo.main(["--root", str(root), "--apply"])
        left = sorted(p.name for p in (root / "notebooks").glob("*.ipynb"))
        assert left == sorted(tidy_repo.FINAL), left
        assert (root / "notebooks/archive/03_modeling.ipynb").exists()
        assert not (root / ".github/modernize").exists() and not (root / ".pytest_cache").exists()
        assert not (root / "service/app/__pycache__").exists()


def test_survey_summary():
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "a.csv"
        f.write_text("respondent,role,language,clear,useful,not_scary,trust,would_use,comment\n"
                     "1,doctor,ru,5,4,5,4,4,good\n2,student,en,3,4,4,5,2,\n3,student,kk,4,4,3,3,5,too long\n", encoding="utf-8")
        text = summarize_survey.summarize(summarize_survey.read(f))
        assert "n = 3" in text and "| The advice is clear | 4.00 | 4 | 67% |" in text
        assert "| student | 2 |" in text and "- good" in text
        f.write_text("respondent,role,language,clear,useful,not_scary,trust,would_use,comment\n1,x,en,6,1,1,1,1,\n", encoding="utf-8")
        assert raises_exit(summarize_survey.read, f)


def test_prepared_data_cell_is_added_once():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "nb.ipynb"
        nb = {"cells": [{"cell_type": "code", "metadata": {}, "source": ["print(1)"], "outputs": [], "execution_count": None}],
              "metadata": {}, "nbformat": 4, "nbformat_minor": 5}
        p.write_text(json.dumps(nb), encoding="utf-8")
        add_prepared_data_cell.main(str(p))
        add_prepared_data_cell.main(str(p))
        cells = json.loads(p.read_text(encoding="utf-8"))["cells"]
        assert len(cells) == 3 and cells[0]["cell_type"] == "markdown" and "DATA_URL" in "".join(cells[1]["source"])
        compile("".join(cells[1]["source"]), "cell", "exec")           # the new cell is valid Python
