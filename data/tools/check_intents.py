#!/usr/bin/env python3
"""Check upstream's Chat_intent.csv and write data/output/prep_report.md.

Usage:
    python data/tools/check_intents.py [Chat_intent.csv] [prepared_input.csv] [DNA.csv]

Hard errors (exit 1): missing/empty or duplicate Intent, row count differs from
the prepared input, a Question or Answer changed, a Question equal to a DNA
entry. Reported for review (not errors): intents that carry a numeric suffix
(upstream's collision handling) and near-duplicate questions.
"""
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def norm(q: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", q.lower()).strip()


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(intent_rows, prepared_rows, dna_questions):
    errors, notes = [], []
    if len(intent_rows) != len(prepared_rows):
        errors.append(f"row count {len(intent_rows)} != prepared input {len(prepared_rows)}")
    seen = {}
    for n, r in enumerate(intent_rows, start=2):
        i = (r.get("Intent") or "").strip()
        if not i:
            errors.append(f"line {n}: empty Intent")
        elif i in seen:
            errors.append(f"line {n}: duplicate Intent '{i}' (first on line {seen[i]})")
        else:
            seen[i] = n
        if re.search(r"\d$", i):
            notes.append(f"line {n}: intent '{i}' ends in a digit (collision suffix from upstream)")
    for a, b in zip(intent_rows, prepared_rows):
        if a["Question"] != b["Question"] or a["Answer"] != b["Answer"]:
            errors.append(f"text changed for Question_ID {b.get('Question_ID', '?')}")
    dna = {norm(q) for q in dna_questions}
    for r in intent_rows:
        if norm(r["Question"]) in dna:
            errors.append(f"question is in DNA.csv: {r['Question']!r}")
    groups = {}
    for r in intent_rows:
        groups.setdefault(norm(r["Question"]), []).append(r["Question"])
    for qs in groups.values():
        if len(qs) > 1:
            notes.append("near-duplicate questions: " + " | ".join(qs))
    return errors, notes


def main(argv) -> int:
    ci = Path(argv[1]) if len(argv) > 1 else REPO / "data/output/Chat_intent.csv"
    prep = Path(argv[2]) if len(argv) > 2 else REPO / "data/output/prepared_input.csv"
    dna_path = Path(argv[3]) if len(argv) > 3 else REPO / "data/input/DNA.csv"
    rows, prepared = read(ci), read(prep)
    dna = [r["Questions"] for r in read(dna_path)]
    errors, notes = check(rows, prepared, dna)
    lines = ["# Intent generation report", "",
             f"- Input rows (prepared): {len(prepared)}",
             f"- Rows with an Intent: {sum(1 for r in rows if (r.get('Intent') or '').strip())}",
             f"- Errors: {len(errors)}", f"- Items for review: {len(notes)}", ""]
    if errors:
        lines += ["## Errors", ""] + [f"- {e}" for e in errors] + [""]
    if notes:
        lines += ["## For review", ""] + [f"- {n}" for n in notes] + [""]
    (REPO / "data/output").mkdir(exist_ok=True)
    (REPO / "data/output/prep_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
