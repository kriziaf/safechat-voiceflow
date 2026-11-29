#!/usr/bin/env python3
"""Prepare the Phase 2 input for upstream's extract_intent.py.

Usage:
    python data/tools/preflight.py [input.csv] [output.csv]

Defaults: data/input/source_qa_active.csv -> data/output/prepared_input.csv

Upstream crashes on questions with fewer than 2 words (no bigram to index).
Those rows are excluded from the prepared copy and listed on stdout; they stay
in the answer table. No wording is invented. All other columns pass through
unchanged so they reappear in upstream's output.
"""
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REQUIRED = ("Question", "Answer", "Source")
MIN_WORDS = 2


def prepare(rows):
    kept, excluded = [], []
    for r in rows:
        if len(r["Question"].split()) < MIN_WORDS:
            excluded.append(r)
        else:
            kept.append(r)
    return kept, excluded


def main(argv) -> int:
    src = Path(argv[1]) if len(argv) > 1 else REPO / "data/input/source_qa_active.csv"
    dst = Path(argv[2]) if len(argv) > 2 else REPO / "data/output/prepared_input.csv"
    with open(src, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        rows = list(reader)
    missing = [c for c in REQUIRED if c not in fields]
    if missing:
        print(f"ERROR: {src.name} is missing columns {missing}", file=sys.stderr)
        return 1
    for n, r in enumerate(rows, start=2):
        if not all((r[c] or "").strip() for c in REQUIRED):
            print(f"ERROR: {src.name} line {n}: empty Question, Answer or Source", file=sys.stderr)
            return 1
    kept, excluded = prepare(rows)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    print(f"{src.name}: {len(rows)} rows -> {dst.name}: {len(kept)} rows")
    for r in excluded:
        print(f"EXCLUDED (fewer than {MIN_WORDS} words): {r['Question']!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
