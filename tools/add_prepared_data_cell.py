"""Adds a 'download the prepared data' option to the top of notebook 01 (safe to run twice).

    python tools/add_prepared_data_cell.py [notebooks/01_data_collection_clean.ipynb]
"""
import json
import sys
from pathlib import Path

MARK = "PREPARED-DATA-OPTION"
MD = f"""<!-- {MARK} -->
## Option A: use the prepared data (no OpenAQ key needed)
Put the link to `tynys_data_bundle.zip` (GitHub Releases) into `DATA_URL` and run the next cell.
Then **skip the rest of this notebook and go to notebook 02**.
Option B (below) collects everything again from OpenAQ and Open-Meteo and needs `OPENAQ_API_KEY` in `.env`."""
CODE = '''# Option A: prepared data
import subprocess, sys
DATA_URL = ""   # e.g. https://github.com/<user>/tynys/releases/download/v1.0/tynys_data_bundle.zip
if DATA_URL:
    subprocess.run([sys.executable, "../tools/get_data.py", DATA_URL], check=True)
else:
    print("DATA_URL is empty. Use option B below (needs OPENAQ_API_KEY).")'''


def main(path: str) -> None:
    p = Path(path)
    nb = json.loads(p.read_text(encoding="utf-8"))
    if any(MARK in "".join(c["source"]) for c in nb["cells"]):
        print("already added")
        return
    md = {"cell_type": "markdown", "metadata": {}, "source": MD.splitlines(True)}
    code = {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": CODE.splitlines(True)}
    nb["cells"] = [md, code] + nb["cells"]
    p.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("added to", p)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "notebooks/01_data_collection_clean.ipynb")
