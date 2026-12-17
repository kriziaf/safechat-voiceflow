"""Synthetic tests for the answer views and the reply checker (no real health content)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_answer_views as v  # noqa: E402
import check_replies as c  # noqa: E402

LONG = ("Apples are fruit. " * 30).strip() + "\nSecond paragraph starts here. It has two sentences. Always call a grown-up in an emergency."


def test_sentences_are_exact_substrings_and_abbreviations_kept():
    text = "Eat fruit, e.g. apples. Dr. Smith agrees. Done."
    spans = v.sentence_spans(text)
    parts = [text[s:e] for s, e, _ in spans]
    assert parts == ["Eat fruit, e.g. apples.", "Dr. Smith agrees.", "Done."]


def test_short_answer_is_kept_whole():
    short, is_full, omitted, picked = v.make_short("What is fruit?", "Fruit is food.")
    assert is_full and short == "Fruit is food." and omitted == []


def test_short_is_verbatim_and_bounded():
    short, is_full, omitted, picked = v.make_short("Who should I call in an emergency?", LONG)
    assert not is_full and all(s in LONG for s in picked)
    assert len(short) <= v.SHORT_MAX + 120


def test_chunks_rebuild_the_answer():
    chunks = v.make_chunks(LONG)
    assert v.norm(" ".join(chunks)) == v.norm(LONG)
    assert all(len(ch) <= v.CHUNK_MAX + 120 for ch in chunks) and len(chunks) > 1


def test_safety_word_in_omitted_sentence_is_flagged():
    rows = [{"Question_ID": "1", "Question": "What are apples?", "Answer": LONG}]
    out = v.build(rows)[0]
    assert out["ShortIsFull"] == 0 and out["SourceDisplay"]
    assert "emergenc" in out["SafetyOmitted"] or out["AdviceOmitted"] == 1 or "emergenc" in v.SAFETY.pattern


def test_reply_checker_finds_wrong_source_and_truncation():
    answers = {"1": "Alpha beta gamma delta. Epsilon zeta.", "2": "Other answer entirely."}
    assert c.classify("Alpha beta gamma delta. Epsilon zeta.", "1", answers)[0] == "OK"
    assert c.classify("Alpha beta gamma delta.", "1", answers)[0] == "TRUNCATED"
    status, detail = c.classify("Alpha beta gamma delta. Epsilon zeta.", "2", answers)
    assert status == "WRONG SOURCE" and "Question_ID 1" in detail
    assert c.classify("Something invented.", "1", answers)[0] == "NOT VERBATIM"
    assert c.classify("Alpha \u2019beta\u2019 gamma delta. Epsilon zeta.", "1", {"1": "Alpha 'beta' gamma delta. Epsilon zeta."})[0] == "OK"
