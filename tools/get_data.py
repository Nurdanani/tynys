"""Downloads the prepared data bundle and unpacks it into the project (no OpenAQ key needed).

    python tools/get_data.py URL [--sha256 HEX] [--root .] [--force]

URL can be a GitHub Releases link, any https link or a local file:// link. Without --force existing files are kept.
"""
import argparse
import hashlib
import os
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def safe_target(root: Path, name: str) -> Path:
    target = (root / name).resolve()
    if root.resolve() not in target.parents and target != root.resolve():
        raise SystemExit(f"unsafe path in the archive: {name}")
    return target


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?", default=os.getenv("TYNYS_DATA_URL"))
    ap.add_argument("--sha256")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    if not a.url:
        raise SystemExit("give the link to tynys_data_bundle.zip (argument or TYNYS_DATA_URL)")
    root = Path(a.root)

    with tempfile.TemporaryDirectory() as tmp:
        zpath = Path(tmp) / "bundle.zip"
        print("downloading", a.url)
        urllib.request.urlretrieve(a.url, zpath)
        if a.sha256:
            h = hashlib.sha256(zpath.read_bytes()).hexdigest()
            if h.lower() != a.sha256.lower():
                raise SystemExit(f"checksum mismatch: expected {a.sha256}, got {h}")
            print("checksum ok")
        with zipfile.ZipFile(zpath) as z:
            names = [n for n in z.namelist() if not n.endswith("/") and n != "MANIFEST.json"]
            targets = {n: safe_target(root, n) for n in names}      # check every path before writing anything
            written = skipped = 0
            for n, target in targets.items():
                if target.exists() and not a.force:
                    skipped += 1
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(n))
                written += 1
    print(f"done: {written} files written, {skipped} kept (use --force to overwrite)")


if __name__ == "__main__":
    main()
