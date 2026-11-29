"""Tests use small synthetic rows, not real dataset content."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_intents  # noqa: E402
import preflight  # noqa: E402


def row(q, a="A", intent=None, qid="1"):
    r = {"Question": q, "Answer": a, "Source": "UNVERIFIED", "Question_ID": qid}
    if intent is not None:
        r["Intent"] = intent
    return r


def test_preflight_excludes_single_word_questions():
    kept, excluded = preflight.prepare([row("Cuts"), row("What is a cut?")])
    assert [r["Question"] for r in kept] == ["What is a cut?"]
    assert [r["Question"] for r in excluded] == ["Cuts"]


def test_check_passes_clean_output():
    prep = [row("What is x?"), row("Who has y?")]
    out = [row("What is x?", intent="x"), row("Who has y?", intent="y")]
    errors, notes = check_intents.check(out, prep, [])
    assert errors == [] and notes == []


def test_check_catches_duplicate_and_empty_intents():
    prep = [row("What is x?"), row("Who has y?")]
    out = [row("What is x?", intent="x"), row("Who has y?", intent="x")]
    errors, _ = check_intents.check(out, prep, [])
    assert any("duplicate Intent" in e for e in errors)
    out[1]["Intent"] = ""
    errors, _ = check_intents.check(out, prep, [])
    assert any("empty Intent" in e for e in errors)


def test_check_catches_changed_text_and_dna_overlap():
    prep = [row("What is x?")]
    out = [row("What is x!", intent="x")]
    errors, _ = check_intents.check(out, prep, [])
    assert any("text changed" in e for e in errors)
    out = [row("What is x?", intent="x")]
    errors, _ = check_intents.check(out, prep, ["what is x"])
    assert any("DNA.csv" in e for e in errors)


def test_check_reports_near_duplicates_and_suffixes():
    prep = [row("Do I need it, now?"), row("Do I need it now?")]
    out = [row(prep[0]["Question"], intent="need_it"), row(prep[1]["Question"], intent="need_it1")]
    errors, notes = check_intents.check(out, prep, [])
    assert errors == []
    assert any("near-duplicate" in n for n in notes) and any("digit" in n for n in notes)
