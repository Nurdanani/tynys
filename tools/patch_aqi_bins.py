"""Puts the current US AQI limits for PM2.5 (EPA, since May 2024) into notebooks 02 and 03 (version 2).

Run from the project root:   python tools/patch_aqi_bins.py
Then run notebook 02 (v2) and notebook 03 (v2) again with Run All.

Only the class limits change, so the regression results stay the same. The service does not use
the classifier any more, so it is correct even without this step; the patch makes the classification
tables in your report agree with the service.
"""
import json
from pathlib import Path

PATCHES = {
    "notebooks/02_cleaning_and_features_v2.ipynb": (
        "bins = [-0.1, 12.0, 35.4, 55.4, 150.4, 250.4, np.inf]",
        "bins = [-0.1, 9.0, 35.4, 55.4, 125.4, 225.4, np.inf]",
    ),
    "notebooks/03_modeling_v2.ipynb": (
        "BINS = [-0.1, 12.0, 35.4, 55.4, 150.4, np.inf]",
        "BINS = [-0.1, 9.0, 35.4, 55.4, 125.4, np.inf]",
    ),
}

for path, (old, new) in PATCHES.items():
    p = Path(path)
    if not p.exists():
        print("not found:", path)
        continue
    nb = json.loads(p.read_text(encoding="utf-8"))
    changed = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if old in src:
            cell["source"] = src.replace(old, new).splitlines(keepends=True)
            changed += 1
    if changed:
        p.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{path}: {changed} cell(s) changed" if changed else f"{path}: already up to date or line not found")
