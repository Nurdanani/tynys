"""Averages the answers of the small user study (see docs/USER_STUDY.md).

    python tools/summarize_survey.py answers.csv [--out docs/USER_STUDY_RESULTS.md]

CSV columns: respondent, role, language, clear, useful, not_scary, trust, would_use, comment   (answers 1-5)
"""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

QUESTIONS = ["clear", "useful", "not_scary", "trust", "would_use"]
TEXT = {"clear": "The advice is clear", "useful": "The advice is useful", "not_scary": "The tone is calm, not frightening",
        "trust": "I trust the advice", "would_use": "I would use the service"}


def read(path: Path) -> list:
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            vals = {}
            for q in QUESTIONS:
                v = int(r[q])
                if not 1 <= v <= 5:
                    raise SystemExit(f"{q} must be 1-5, got {v} (respondent {r.get('respondent')})")
                vals[q] = v
            rows.append({**r, **vals})
    if not rows:
        raise SystemExit("the file has no answers")
    return rows


def summarize(rows: list) -> str:
    lines = [f"# User study results (n = {len(rows)})", "", "| Question | Mean | Median | Share of 4-5 |", "|---|---|---|---|"]
    for q in QUESTIONS:
        v = [r[q] for r in rows]
        lines.append(f"| {TEXT[q]} | {statistics.mean(v):.2f} | {statistics.median(v):g} | {100 * sum(x >= 4 for x in v) / len(v):.0f}% |")
    roles = defaultdict(list)
    for r in rows:
        roles[r.get("role") or "unknown"].append(r)
    lines += ["", "## By role", "", "| Role | n | " + " | ".join(QUESTIONS) + " |", "|---|---|" + "---|" * len(QUESTIONS)]
    for role, rs in sorted(roles.items()):
        lines.append(f"| {role} | {len(rs)} | " + " | ".join(f"{statistics.mean(x[q] for x in rs):.2f}" for q in QUESTIONS) + " |")
    comments = [r["comment"].strip() for r in rows if (r.get("comment") or "").strip()]
    if comments:
        lines += ["", "## Comments", ""] + [f"- {c}" for c in comments]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    text = summarize(read(Path(a.csv)))
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print("written", a.out)
    print(text)


if __name__ == "__main__":
    main()
