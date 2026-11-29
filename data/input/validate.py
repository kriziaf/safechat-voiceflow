#!/usr/bin/env python3
"""Validate the Phase 1 input CSVs.

Usage:
    python data/input/validate.py [source_qa.csv] [DNA.csv]

Checks:
  * source_qa.csv has Question, Answer, Source headers (Timestamp optional,
    must be an integer if present; Region optional, must be BC/Canada,
    Other non-US or Unspecified if present) and no empty cells.
  * No duplicate Questions (case-insensitive, trimmed).
  * DNA.csv has a Questions header and no empty rows.
Sources starting with UNVERIFIED or PLACEHOLDER pass but are counted as warnings
so the gap stays visible. Exits non-zero on any error.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNTRUSTED = {"UNVERIFIED", "PLACEHOLDER"}
REGIONS = {"BC/Canada", "Other non-US", "Unspecified"}


def read(path: Path):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return r.fieldnames or [], list(r)


def check_qa(path: Path, errors: list, warnings: list) -> None:
    headers, rows = read(path)
    for col in ("Question", "Answer", "Source"):
        if col not in headers:
            errors.append(f"{path.name}: missing header '{col}'")
    if errors:
        return
    seen = {}
    for n, row in enumerate(rows, start=2):  # line 1 is the header
        for col in ("Question", "Answer", "Source"):
            if not (row.get(col) or "").strip():
                errors.append(f"{path.name} line {n}: empty {col}")
        ts = (row.get("Timestamp") or "").strip()
        if ts and not ts.isdigit():
            errors.append(f"{path.name} line {n}: Timestamp '{ts}' is not an integer")
        region = (row.get("Region") or "").strip()
        if "Region" in headers and region not in REGIONS:
            errors.append(f"{path.name} line {n}: Region '{region}' is not one of {sorted(REGIONS)}")
        key = (row.get("Question") or "").strip().lower()
        if key in seen:
            errors.append(f"{path.name} line {n}: duplicate Question (first on line {seen[key]})")
        else:
            seen[key] = n
    untrusted = sum(1 for r in rows if (r.get("Source") or "").strip().startswith(tuple(UNTRUSTED)))
    if untrusted:
        warnings.append(f"{path.name}: {untrusted} of {len(rows)} rows have an untrusted Source")
    print(f"{path.name}: {len(rows)} rows checked")


def check_dna(path: Path, errors: list) -> None:
    headers, rows = read(path)
    if "Questions" not in headers:
        errors.append(f"{path.name}: missing header 'Questions'")
        return
    for n, row in enumerate(rows, start=2):
        if not (row.get("Questions") or "").strip():
            errors.append(f"{path.name} line {n}: empty row")
    print(f"{path.name}: {len(rows)} rows checked")


def main(argv) -> int:
    qa = Path(argv[1]) if len(argv) > 1 else HERE / "source_qa.csv"
    dna = Path(argv[2]) if len(argv) > 2 else HERE / "DNA.csv"
    errors, warnings = [], []
    check_qa(qa, errors, warnings)
    check_dna(dna, errors)
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:", e)
    print("FAILED" if errors else "OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
