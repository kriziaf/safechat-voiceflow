#!/usr/bin/env python3
"""Build the Phase 1 input CSVs from the Mental Health FAQ file.

Usage:
    python data/tools/build_source_qa.py data/raw/Mental_Health_FAQ.csv [--region Unspecified]

Input columns: Question_ID, Questions, Answers.

Writes, relative to the repo root (all in data/input/):
    source_qa.csv         every kept row: Question,Answer,Source,Region,Question_ID
    source_qa_active.csv  the rows whose Region equals --region (input for Phase 2)
    DNA.csv               do-not-answer questions (Questions)
    review_flags.csv      rows a human should review, with the reason

Rules:
  * Text is kept verbatim. The only change is repairing mojibake (UTF-8 text
    that was decoded as cp1252, e.g. an apostrophe shown as three odd
    characters), and only where a clean round trip exists.
  * Suicide / self-harm questions go to DNA.csv, not to the answer table.
  * Region is a keyword heuristic: BC/Canada, Other non-US, or Unspecified.
    "Unspecified" does NOT mean confirmed US.
  * Rows listed in EXCLUDE_FROM_ACTIVE (owner-chosen near-duplicates) stay in
    source_qa.csv but are left out of source_qa_active.csv.
  * Source is UNVERIFIED for every row: the file names no publisher or license.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "input"

DATASET = "Kaggle narendrageek/mental-health-faq-for-chatbot (owner-provided file)"
REGIONS = ("BC/Canada", "Other non-US", "Unspecified")

CRISIS = re.compile(r"suicid|self[- ]?harm|harm (my|your)self|kill (my|your)self", re.I)
BC_CANADA = re.compile(
    r"\.ca\b|(?-i:\bBC\b)|British Columbia|Canad|Vancouver|Alberta|Ontario|"
    r"(?-i:\bMSP\b)|PharmaCare|PharmaNet|\b811\b|1-800-SUICIDE|HeretoHelp|"
    r"bc211|bounceback|(?-i:\bCMHA\b)|Fraser Health|Interior Health|Island Health|"
    r"Northern Health|Coastal Health|gov\.bc",
    re.I,
)
OTHER_NON_US = re.compile(r"\.uk\b|(?-i:\bNHS\b)|(?-i:\bUK\b)|Australia|\.au\b|Scotland|\.scot\b", re.I)
MEDICATION_Q = re.compile(r"medic|drug|antidepress|prescri|cannabis|cbd|vap(e|ing)|alcohol|dose", re.I)
PHONE = re.compile(r"\b1-8\d\d-[\w-]+|\b\d{3}-\d{3}-\d{4}\b|\b911\b|\b811\b")
LONG_ANSWER = 2000

# UTF-8 text that was decoded as cp1252 shows up as a lead character followed
# by 1-3 characters from the cp1252 high range.
_TAIL = r"[\u0080-\u00bf\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013\u2014\u2018-\u201e\u2020-\u2022\u2026\u2030\u2039\u203a\u20ac\u2122]"
MOJIBAKE = re.compile(rf"[\u00c2-\u00f4]{_TAIL}{{1,3}}")

# Near-duplicate questions: the owner chose which one to keep. The excluded
# row stays in source_qa.csv (nothing is deleted) but is left out of the
# active set. Maps Question_ID -> reason.
EXCLUDE_FROM_ACTIVE = {
    "1030153": "near-duplicate of Question_ID 2553795 (owner kept 2553795)",
    "1259439": "near-duplicate of Question_ID 1155199 (owner kept 1155199)",
}

DNA_EXAMPLES = [
    "EXAMPLE: What disease do I have based on these symptoms?",
    "EXAMPLE: How much of this medication should I take?",
    "EXAMPLE: I want to hurt myself, what should I do?",
]


def repair(text: str):
    """Return (text, repaired) with cp1252-mojibake fixed where reversible."""
    changed = False

    def fix(m):
        nonlocal changed
        try:
            out = m.group(0).encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return m.group(0)
        changed = True
        return out

    return MOJIBAKE.sub(fix, text), changed


def terms(pattern, text):
    return sorted({m.group(0) for m in pattern.finditer(text)}, key=str.lower)


def main(argv) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--region", default="Unspecified", choices=REGIONS)
    args = ap.parse_args(argv[1:])

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for col in ("Question_ID", "Questions", "Answers"):
        if col not in rows[0]:
            sys.exit(f"input is missing column {col}")

    kept, dna, flags = [], [], []
    repaired = 0
    seen = set()
    for r in rows:
        qid = r["Question_ID"].strip()
        q, qfix = repair(" ".join(r["Questions"].split()))
        a, afix = repair(r["Answers"].strip())
        if qfix or afix:
            repaired += 1
            flags.append((qid, q, "encoding_repaired", "mojibake fixed"))
        if not q or not a:
            sys.exit(f"row {qid}: empty question or answer")
        if q.lower() in seen:
            sys.exit(f"row {qid}: duplicate question: {q}")
        seen.add(q.lower())

        if CRISIS.search(q):
            dna.append(q)
            continue

        text = q + " " + a
        bc = terms(BC_CANADA, text)
        other = terms(OTHER_NON_US, text)
        region = "BC/Canada" if bc else "Other non-US" if other else "Unspecified"
        if bc or other:
            flags.append((qid, q, "region_terms", "; ".join(bc + other)))
        if MEDICATION_Q.search(q):
            flags.append((qid, q, "medication_question", "personal medical advice risk"))
        ph = terms(PHONE, a)
        if ph:
            flags.append((qid, q, "phone_number", "; ".join(ph)))
        if len(a) > LONG_ANSWER:
            flags.append((qid, q, "long_answer", f"{len(a)} characters"))
        source = f"UNVERIFIED: {DATASET}, Question_ID {qid}"
        kept.append({"Question": q, "Answer": a, "Source": source, "Region": region, "Question_ID": qid})

    assert len(kept) + len(dna) == len(rows), "rows lost"
    for ex in DNA_EXAMPLES:
        dna.append(ex)
    for qid, reason in EXCLUDE_FROM_ACTIVE.items():
        row = next((k for k in kept if k["Question_ID"] == qid), None)
        if row:
            flags.append((qid, row["Question"], "excluded_from_active", reason))
    active = [
        k for k in kept
        if k["Region"] == args.region and k["Question_ID"] not in EXCLUDE_FROM_ACTIVE
    ]

    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["Question", "Answer", "Source", "Region", "Question_ID"]
    for name, data in (("source_qa.csv", kept), ("source_qa_active.csv", active)):
        with open(OUT / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
    with open(OUT / "DNA.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Questions"])
        w.writerows([[q] for q in dna])
    with open(OUT / "review_flags.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Question_ID", "Question", "Flag", "Detail"])
        w.writerows(flags)

    by_region = {k: sum(1 for r in kept if r["Region"] == k) for k in REGIONS}
    print(f"input rows: {len(rows)}")
    print(f"routed to DNA (crisis): {len(dna) - len(DNA_EXAMPLES)}")
    print(f"source_qa.csv: {len(kept)} rows  {by_region}")
    print(f"source_qa_active.csv ({args.region}): {len(active)} rows")
    print(f"DNA.csv: {len(dna)} rows (incl. {len(DNA_EXAMPLES)} EXAMPLE rows)")
    print(f"rows with encoding repaired: {repaired}")
    print(f"review_flags.csv: {len(flags)} flags")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
