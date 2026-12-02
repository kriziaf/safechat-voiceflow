#!/usr/bin/env python3
"""Build shorter, chat-friendly views of each active answer.

Usage:
    python data/tools/build_answer_views.py [source_qa_active.csv] [out_dir]

Defaults: data/input/source_qa_active.csv -> data/output/

For every answer this writes two views, both made ONLY of text copied from the
original answer (nothing is rewritten or generated):

  Short   a few sentences picked to answer the question (question-aware), in
          their original order. Answers up to SHORT_FULL_MAX characters are
          kept whole.
  Chunks  the full answer cut at sentence boundaries into messages of about
          CHUNK_MAX characters, so a long answer can be sent as several short
          chat messages. Joining the chunks gives back the whole answer.

Outputs:
  answer_views.csv          Question_ID, Question, Short, ShortIsFull, Chunks
                            (a JSON list), counts and review flags
  answer_views_report.md    counts and the rows a person must check

A shorter version can leave out an important warning, so every row whose Short
omits a sentence with a safety word is flagged. A person reviews all Short
versions before use.
"""
import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

SHORT_FULL_MAX = 450   # answers this short are shown whole
SHORT_MAX = 400        # target size of a Short view
CHUNK_MAX = 300        # target size of one chat message
PARA_BREAK_MIN = 150   # start a new chunk at a paragraph break once this long

SOURCE_DISPLAY = "Mental Health FAQ (source not yet verified)"  # shown to users; never the internal Source string

ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "vs.", "Dr.", "Mr.", "Mrs.", "Ms.", "U.S.", "St.", "No.")
STOP = set("""a an and are as at be been but by can could do does for from had has have how i if in into is it its
may might more most not of on or our should so some such than that the their them then there these they this those
to was we were what when where which who whom why will with would you your about also any each other""".split())
SAFETY = re.compile(
    r"emergenc|\b911\b|\b988\b|crisis|suicid|self-harm|harm|danger|overdose|withdrawal|side effect|"
    r"stop taking|do not stop|never stop",
    re.I,
)
ADVICE = re.compile(r"\b(doctor|physician|talk to|speak with|consult|call)\b", re.I)


def sentence_spans(text):
    """Return [(start, end, starts_paragraph)] spans into the ORIGINAL text."""
    masked = text
    for ab in ABBREVIATIONS:
        masked = masked.replace(ab, ab.replace(".", "\x00"))
    pattern = re.compile(r"([.!?][\"”’)]*)(\s+)(?=[\"“(]?[A-Z0-9])|(\n+)")
    spans, start, para = [], 0, True
    for m in pattern.finditer(masked):
        if m.group(3) is not None:
            end, nxt, next_para = m.start(3), m.end(3), True
        else:
            end, nxt, next_para = m.end(1), m.end(2), "\n" in m.group(2)
        if text[start:end].strip():
            spans.append((start, end, para))
        start, para = nxt, next_para
    if text[start:].strip():
        spans.append((start, len(text.rstrip()), para))
    return spans


def stems(text):
    out = []
    for w in re.findall(r"[a-z']+", text.lower().replace("’", "'")):
        w = w.strip("'")
        if len(w) < 3 or w in STOP:
            continue
        for suf in ("ing", "ed", "es", "s"):
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                w = w[: -len(suf)]
                break
        out.append(w)
    return out


def make_short(question, answer):
    if len(answer) <= SHORT_FULL_MAX:
        return answer, True, [], [answer]
    spans = sentence_spans(answer)
    sents = [answer[s:e] for s, e, _ in spans]
    q_terms = set(stems(question))
    freq = {}
    for t in stems(answer):
        freq[t] = freq.get(t, 0) + 1
    top = {t for t, _ in sorted(freq.items(), key=lambda kv: -kv[1])[:12]}
    scored = []
    for i, s in enumerate(sents):
        st = set(stems(s))
        overlap = len(st & q_terms) / max(1, len(q_terms))
        central = len(st & top) / max(1, len(st))
        heading = len(s) < 80 and not re.search(r"[.!?:]$", s.strip())
        score = 2.0 * overlap + 0.6 * central + (0.5 if i == 0 else 0.0) - (0.3 if len(s) > 300 else 0.0) - (3.0 if heading else 0.0)
        scored.append((score, i))
    chosen, total = [], 0
    for score, i in sorted(scored, key=lambda x: (-x[0], x[1])):
        cost = len(sents[i]) + (1 if chosen else 0)
        if chosen and total + cost > SHORT_MAX:
            continue
        chosen.append(i)
        total += cost
        if total >= SHORT_MAX * 0.75:
            break
    chosen.sort()
    omitted = [sents[i] for i in range(len(sents)) if i not in chosen]
    picked = [sents[i] for i in chosen]
    return " ".join(picked), False, omitted, picked


def make_chunks(answer):
    spans = sentence_spans(answer)
    chunks, cur = [], ""
    for s, e, para in spans:
        sent = answer[s:e]
        if cur and (len(cur) + 1 + len(sent) > CHUNK_MAX or (para and len(cur) >= PARA_BREAK_MIN)):
            chunks.append(cur)
            cur = ""
        cur = (cur + " " + sent) if cur else sent
    if cur:
        chunks.append(cur)
    return chunks


def norm(text):
    return " ".join(text.split())


def build(rows):
    out = []
    for r in rows:
        q, a = r["Question"], r["Answer"]
        short, is_full, omitted, picked = make_short(q, a)
        chunks = make_chunks(a)
        assert norm(" ".join(chunks)) == norm(a), f"chunks do not rebuild answer {r.get('Question_ID')}"
        assert all(s in a for s in picked), f"short is not verbatim {r.get('Question_ID')}"
        out.append({
            "Question_ID": r.get("Question_ID", ""),
            "Question": q,
            "SourceDisplay": SOURCE_DISPLAY,
            "Short": short,
            "ShortIsFull": int(is_full),
            "ShortStatus": "whole answer" if is_full else "DRAFT: needs human review",
            "Chunks": json.dumps(chunks, ensure_ascii=False),
            "ChunkCount": len(chunks),
            "FullChars": len(a),
            "ShortChars": len(short),
            "SafetyOmitted": "; ".join(sorted({m.group(0).lower() for s in omitted for m in SAFETY.finditer(s)})),
            "AdviceOmitted": int(any(ADVICE.search(s) for s in omitted)),
        })
    return out


def report(views):
    shortened = [v for v in views if not v["ShortIsFull"]]
    lines = ["# Answer views report", "",
             f"- Answers: {len(views)} ({len(views) - len(shortened)} short enough to keep whole, {len(shortened)} shortened)",
             f"- Chunks per answer: min {min(v['ChunkCount'] for v in views)}, max {max(v['ChunkCount'] for v in views)}",
             f"- Shortened rows whose Short omits a safety word: {sum(1 for v in shortened if v['SafetyOmitted'])}",
             f"- Shortened rows whose Short omits advice to see a doctor or call: {sum(v['AdviceOmitted'] for v in shortened)}",
             "", "**Every shortened Short is a draft.** The picker is a simple sentence scorer over text that contains stray fragments, so it can keep a fragment or drop a warning (for example advice to ask a doctor before stopping a medicine). A person approves or rewrites each one; until then use the Chunks view, which is lossless. Rows below need the closest look.", "",
             "| Question ID | Question | Full | Short | Chunks | Safety words omitted |", "|---|---|---|---|---|---|"]
    for v in shortened:
        if v["SafetyOmitted"] or v["AdviceOmitted"]:
            lines.append(f"| {v['Question_ID']} | {v['Question']} | {v['FullChars']} | {v['ShortChars']} | {v['ChunkCount']} | "
                         f"{v['SafetyOmitted'] or ('advice' if v['AdviceOmitted'] else '')} |")
    return "\n".join(lines) + "\n"


def main(argv):
    src = Path(argv[1]) if len(argv) > 1 else REPO / "data/input/source_qa_active.csv"
    out_dir = Path(argv[2]) if len(argv) > 2 else REPO / "data/output"
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    views = build(rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "answer_views.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(views[0].keys()))
        w.writeheader()
        w.writerows(views)
    (out_dir / "answer_views_report.md").write_text(report(views), encoding="utf-8")
    print(report(views))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
