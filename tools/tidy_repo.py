"""Puts the repository in order. By default it only SHOWS what it would do; add --apply to do it.

    python tools/tidy_repo.py            # list
    python tools/tidy_repo.py --apply    # do it

- keeps one final set of notebooks, moves the others to notebooks/archive/
- removes .github/modernize (tool telemetry), __pycache__, .pytest_cache, .ipynb_checkpoints
- warns about .venv and about secrets that git tracks
"""
import argparse
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ["01_data_collection_clean.ipynb", "02_cleaning_and_features_v2.ipynb", "03_modeling_v2.ipynb"]
JUNK_DIRS = [".github/modernize", ".pytest_cache"]
JUNK_NAMES = ["__pycache__", ".ipynb_checkpoints"]


def plan(root: Path, keep: list) -> list:
    actions = []
    nb = root / "notebooks"
    if nb.exists():
        for f in sorted(nb.glob("*.ipynb")):
            if f.name not in keep:
                actions.append(("move", f, nb / "archive" / f.name))
    for d in JUNK_DIRS:
        if (root / d).exists():
            actions.append(("delete", root / d, None))
    for name in JUNK_NAMES:
        for d in root.rglob(name):
            if ".venv" in d.parts or "venv" in d.parts:
                continue
            actions.append(("delete", d, None))
    return actions


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--keep", nargs="*", default=FINAL)
    a = ap.parse_args(argv)
    root = Path(a.root)
    actions = plan(root, a.keep)
    for kind, src, dst in actions:
        print(("MOVE   " if kind == "move" else "DELETE ") + str(src.relative_to(root)) + (f" -> {dst.relative_to(root)}" if dst else ""))
        if a.apply:
            if kind == "move":
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
            else:
                shutil.rmtree(src, ignore_errors=True)
    if not actions:
        print("nothing to tidy")
    if (root / ".venv").exists():
        print("NOTE: .venv exists. Do not put it into git or into a zip (it is in .gitignore).")
    try:
        tracked = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, timeout=20).stdout.split()
        bad = [t for t in tracked if t == ".env" or t.endswith("/.env")]
        if bad:
            print("WARNING: git tracks secret files:", bad, "-> run: git rm --cached", bad[0])
    except Exception:
        pass
    print("applied." if a.apply else "dry run only; add --apply to do it.")


if __name__ == "__main__":
    main()
