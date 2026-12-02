#!/usr/bin/env python3
"""Check bot replies against the stored answers (traceability and truncation).

Usage:
    python data/tools/check_replies.py replies.txt [source_qa.csv]

replies.txt holds replies copied from the bot in this shape, one after another:

    Here is what my source says about <topic>:

    <answer text> Source: ... Question_ID <number>.

For each reply the checker reports:
  * WRONG SOURCE   the answer text is not in the row the Source line cites;
                   it names the row the text really comes from
  * NOT VERBATIM   the text matches no stored answer (it was changed or made up)
  * TRUNCATED      the text is only part of the stored answer
  * OK             the text is the stored answer for the cited row
Quote marks are compared as equivalent, since Voiceflow may straighten them.
Exits non-zero if any reply is not OK.
"""
import csv
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

REPLY = re.compile(
    r"(?P<lead>Here is what my source says[^\n]*:)\s*(?P<body>.*?)\s*Source:[^\n]*?Question_ID\s+(?P<qid>\d+)\.?",
    re.S,
)
QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "—": "-", "–": "-"})


def norm(text: str) -> str:
    return " ".join(text.translate(QUOTES).split())


def classify(body, qid, answers):
    """Return (status, detail). answers maps Question_ID -> stored answer."""
    b = norm(body)
    cited = norm(answers.get(qid, ""))
    if not cited:
        return "UNKNOWN ID", f"Question_ID {qid} is not in the table"
    if b == cited:
        return "OK", ""
    if cited.startswith(b) or b in cited:
        return "TRUNCATED", f"{len(b)} of {len(cited)} characters of the cited answer"
    head = b[:80]
    actual = [k for k, a in answers.items() if head in norm(a)]
    if actual:
        true_len = len(norm(answers[actual[0]]))
        part = "" if len(b) >= true_len else f"; it also shows only {len(b)} of {true_len} characters"
        return "WRONG SOURCE", f"text is from Question_ID {', '.join(actual)}, but the reply cites {qid}{part}"
    return "NOT VERBATIM", "text matches no stored answer"


def main(argv) -> int:
    if len(argv) < 2:
        sys.exit(__doc__)
    text = Path(argv[1]).read_text(encoding="utf-8")
    src = Path(argv[2]) if len(argv) > 2 else REPO / "data/input/source_qa.csv"
    with open(src, newline="", encoding="utf-8") as f:
        answers = {r["Question_ID"]: r["Answer"] for r in csv.DictReader(f)}
    found = list(REPLY.finditer(text))
    if not found:
        print("No replies found in the expected shape (see --help text in the file).")
        return 1
    bad = 0
    for n, m in enumerate(found, start=1):
        status, detail = classify(m.group("body"), m.group("qid"), answers)
        bad += status != "OK"
        print(f"{n}. {status}  {m.group('lead')[:70]}  {detail}")
    print(f"{len(found)} replies checked, {bad} not OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
