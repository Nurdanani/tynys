"""Packs the prepared data and the trained model into one zip, to be uploaded to GitHub Releases (or Drive).
People who want to reproduce the work without an OpenAQ key download it with tools/get_data.py.

    python tools/make_data_bundle.py [--root .] [--out tynys_data_bundle.zip]
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "data/interim/stations_selected.csv",
    "data/interim/station_coverage.csv",
    "data/interim/pm25_weather_raw.csv",
    "data/raw/weather_hourly.csv",
    "data/processed/features_v2.csv.gz",
]
MODEL_GLOBS = ["models/*_v2.*", "models/meta_v2.json", "models/stations.csv"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(root: Path) -> list:
    found = [root / f for f in FILES if (root / f).exists()]
    for g in MODEL_GLOBS:
        found += sorted(root.glob(g))
    seen, out = set(), []
    for p in found:
        if p not in seen:
            seen.add(p); out.append(p)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", default="tynys_data_bundle.zip")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    files = collect(root)
    if not files:
        raise SystemExit("no data files found; run notebooks 01-03 first")
    manifest = {}
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            rel = p.relative_to(root).as_posix()
            z.write(p, rel)
            manifest[rel] = {"bytes": p.stat().st_size, "sha256": sha256(p)}
        z.writestr("MANIFEST.json", json.dumps(manifest, indent=2))
    size = Path(a.out).stat().st_size
    print(f"{a.out}: {len(files)} files, {size / 1e6:.1f} MB")
    print("sha256 of the zip (put it next to the link):", sha256(Path(a.out)))


if __name__ == "__main__":
    main()
