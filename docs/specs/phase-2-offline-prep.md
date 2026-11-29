# Phase 2 spec: Offline preparation (B2 Intent Generator now, B3 Paraphraser later)

Status: step 1 built and run; steps 2 and 3 pending.

## Context

Plan B, Phase 2 originally ran both upstream scripts (`extract_intent.py`, `paraphraser.py`). It is now reordered because the paraphraser is optional in SafeChat: it only augments training data and does not affect provenance, the do-not-answer list or grounding. Upstream's own `config.json` has a `"Paraphrasing": "ON"` switch, and Voiceflow's knowledge base matches by meaning, so paraphrases may help little there.

Input: `data/input/source_qa_active.csv` (51 rows, region default US by owner decision; `Source` UNVERIFIED; the "US" label is an assumption, not a verification).

Constraint: upstream (`ai4society/trustworthy-chatbot`) has no LICENSE file, so its code is never copied or modified here. This repo holds wrapper scripts that run an untouched clone pinned at `b0d14abeed896d7805ba12e570da7088d3a16853` (2025-08-18).

## Order of work

### 1. Now: intent generation (done)

`extract_intent.py` reads `data/input/<file>` (needs a `Question` column) and writes `data/input/Chat_intent.csv` with an `Intent` column. It needs no model download, only NLTK data.

Delivered in `data/tools/`:

| File | Purpose |
|---|---|
| `setup_upstream.sh` | Clone upstream outside this repo at the pinned commit; build a Python 3.11 venv with `nltk` and `pandas<3`; fetch NLTK data (`stopwords`, `wordnet`, `punkt`) directly with curl, because NLTK's downloader refuses to fetch through an HTTPS proxy (its SSRF guard) |
| `preflight.py` | Check the input; exclude questions with fewer than 2 words (upstream raises `IndexError` on them; none in the current data); write `data/output/prepared_input.csv` |
| `run_intent_generation.sh` | Refuse to run if the clone is off the pinned commit or modified; run the script; copy `Chat_intent.csv` into `data/output/`; restore the clone; run the checks |
| `check_intents.py` | Fail on empty or duplicate intents, changed text, row-count mismatch or a question that is in `DNA.csv`; list collision suffixes and near-duplicate questions in `data/output/prep_report.md` |
| `tests/test_tools.py` | pytest with synthetic fixtures |

Outputs committed (owner decision, same UNVERIFIED caveat as Phase 1): `data/output/Chat_intent.csv`, `data/output/prep_report.md`.

Result: 51 of 51 rows have a unique intent, no errors. The owner kept Question_ID 2553795 of the "find a mental health professional" pair (the other, 1030153, is excluded from the active set), so it now has the plain intent `find_mental_health_professional`. Still open: one intent carries upstream's collision suffix (`become_involved_treatment_need1`) because two treatment questions differ only by a comma, so one should be dropped from the data.

### 2. Phase 3: Voiceflow flow with the 51 questions as they are

Build the flow and test matching without paraphrases. `Chat_intent.csv` gives each question a stable intent name. How Voiceflow takes intents (bulk file vs API), whether it needs them at all, and whether `Source` and `Region` survive knowledge-base retrieval are Phase 3 questions.

### 3. Last, only if matching is weak: paraphrases

Two routes, chosen then:

- **Upstream T5 model** (`prithivida/parrot_paraphraser_on_T5`): faithful to SafeChat B3 but needs `huggingface.co` allowed for this environment (currently blocked; needs the owner's approval), Python 3.8-3.11 pins (`torch==2.1.0`, `transformers==4.34.1`) and a roughly 1 GB model download. Its license is unchecked.
- **Our own paraphrase script**: no upstream code, no Hugging Face download, same review checks.

Whichever is used, the output must pass these checks before committing: no paraphrase equal to a `DNA.csv` entry; no paraphrase shared between two intents; paraphrases containing medication words flagged; a human reads a sample, because for health content a drifting paraphrase can route to the wrong answer.

## Verification

1. `python -m pytest data/tools/tests` passes.
2. `bash data/tools/setup_upstream.sh` then `bash data/tools/run_intent_generation.sh` completes; the upstream clone's `git status` is clean afterwards.
3. `data/output/prep_report.md` shows 51 rows, 0 errors.

## Decisions

- Region: default US (owner), assumption only.
- Outputs: committed to this repo (owner).
- Paraphraser: optional, last, only if needed (owner).
- Pinned upstream commit: `b0d14abeed896d7805ba12e570da7088d3a16853`.

## Open items

1. Which of the two near-duplicate treatment questions (1155199 or 1259439) to keep.
2. Whether Voiceflow needs the generated intents at all (answered in Phase 3).
