# Phase 2 spec: Offline preparation (B2 Intent Generator, B3 Paraphraser)

Status: draft for owner review. Nothing in this spec is built yet.

## Context

Plan B, Phase 2: "Run `extract_intent.py` and `paraphraser.py` from a local clone of the upstream project." Phase 1 produced `data/input/source_qa.csv` (97 rows tagged by `Region`, `Source` = UNVERIFIED), `data/input/source_qa_active.csv` (52 rows with `Region` = `Unspecified`, the input for this phase) and `data/input/DNA.csv`. The data is the Mental Health FAQ, about half of which is written for British Columbia, Canada. Phase 2 turns the questions into intents and paraphrases so Phase 3 can build Voiceflow intents and the knowledge base.

Constraint: upstream (`ai4society/trustworthy-chatbot`) has no LICENSE file, so its code is **not copied or modified here**. This repo only holds wrapper scripts that run an untouched upstream clone and collect its output.

## What upstream does (read from commit `b0d14abe`, 2025-08-18)

| Script | Input | Output | Notes |
|---|---|---|---|
| `code/extract_intent.py [-f FILE]` | `data/input/<FILE>` (default `Chat.csv`), needs a `Question` column; paths are relative to the upstream repo root | `data/input/Chat_intent.csv` (adds an `Intent` column) | N-gram intent (up to 5 words) with stopwords removed. Downloads NLTK data (`punkt`, `stopwords`, `wordnet`) at start. |
| `code/paraphraser.py` | Hard-coded `data/input/Chat_intent.csv` | `data/input/paraphrased.json` (`{question: [paraphrases]}`) | Hugging Face model `prithivida/parrot_paraphraser_on_T5`, 6 beams-search results per question. Downloads the model on first run. |

Pinned upstream environment: Python 3.8, `torch==2.1.0`, `transformers==4.34.1`, `sentencepiece==0.1.99`, plus `nltk`, `pandas`.

## Problems found while reading the scripts

1. **Single-word questions crash the intent script.** With one word there is no bigram, and `extract_intent` indexes `bigrams[0]`, which raises `IndexError`. The current data has none (every question has 3 or more words), but a different dataset could, so `preflight.py` keeps this check.
2. **Unique-intent assertion.** The script asserts that all intents are unique and then rewrites collisions pairwise. Similar questions can still collide; the run must be checked, not assumed.
3. **Hard-coded paths.** Both scripts read and write `data/input/` inside the upstream clone, so inputs must be copied there and outputs copied back out.
4. **Paraphrases can change meaning.** For health content, a paraphrase that drifts (for example to a different body part or a medication question) would route users to the wrong answer or around the do-not-answer list.
5. **Near-duplicate questions.** Two questions differ only by a comma ("If I become involved in treatment, what do I need to know?" and the same without the comma). They will produce colliding intents; the merge report must list them and the owner should decide which one to keep.
6. **Long answers.** 32 answers exceed 2,000 characters (max about 8,500). Not a Phase 2 problem, but it affects Phase 3 chunking and the extractive summary.
7. Upstream's model and NLTK data have their own terms; their licenses have not been checked.

## Deliverables

```
data/tools/
  setup_upstream.sh          clone upstream to a path OUTSIDE this repo at the pinned commit; create a Python 3.10/3.11 venv; install pinned deps
  preflight.py               check source_qa.csv for rows upstream cannot handle; write a prepared copy
  run_offline_prep.sh        copy prepared CSV into the clone, run both scripts, copy outputs back
  merge_outputs.py           join Chat_intent.csv + paraphrased.json into one neutral file; run safety checks
data/output/
  Chat_intent.csv            copied from upstream output (Question, Answer, Source, Intent)
  paraphrased.json           copied from upstream output
  intents_utterances.json    neutral merged file for Phase 3 (see below)
  prep_report.md             counts and flagged rows
data/tools/tests/            pytest for preflight.py and merge_outputs.py
docs/offline-prep.md         how to run, versions, what to review
```

### `preflight.py`

- Reads `data/input/source_qa.csv`; fails on the Phase 1 validator's errors.
- Flags questions with fewer than 2 words (the crash case; none in the current data). Default action: **exclude them from the prepared copy and list them in the report**; they stay in the knowledge base. No wording is invented by the script.
- Reads `data/input/source_qa_active.csv` by default, so only the chosen region goes through paraphrasing.
- Writes the prepared copy with the columns upstream expects (`Question`, `Answer`, `Source`; `Timestamp` added empty) to a temporary path.

### `run_offline_prep.sh`

1. Takes the upstream clone path as an argument or `UPSTREAM_DIR` (no default inside this repo).
2. Refuses to run if the clone is not at the pinned commit or has local modifications.
3. Copies the prepared CSV to `<clone>/data/input/`, runs `python code/extract_intent.py -f <file>` then `python code/paraphraser.py` from the clone root.
4. Copies `Chat_intent.csv` and `paraphrased.json` to `data/output/` and leaves the clone otherwise unchanged.

### `merge_outputs.py` and checks

Produces `intents_utterances.json`: a list of `{intent, question, answer, source, utterances: [question + paraphrases]}`. The format is deliberately Voiceflow-neutral, because how Voiceflow takes intents (bulk file vs API) is still an open question for Phase 3. Checks, all written to `prep_report.md`:

- every `Intent` unique and non-empty (re-asserts upstream's claim);
- no paraphrase duplicated across two different intents (ambiguous routing);
- no paraphrase or question equal to a `DNA.csv` entry (would route a deflect question to an answer);
- paraphrases that contain a medicine/cream word (`medicine`, `cream`, ...) are flagged, since those questions are meant to be deflected;
- paraphrase count per question (expect up to 6), and any question with none.

Flagged items are listed for human review; the script does not silently delete utterances unless an option such as `--drop-flagged` is passed.

## Where it runs

The pinned environment (Python 3.8, `torch==2.1.0`) will not install on this session's Python 3.13, and the first run downloads the Hugging Face model and NLTK data from hosts this session may not allow. Options in open question 2.

## Verification

1. `pytest data/tools/tests` passes (preflight flags single-word questions in a small synthetic fixture; merge catches planted collisions).
2. `run_offline_prep.sh` completes against the pinned upstream clone; the clone's `git status` is clean afterwards apart from its own gitignored outputs.
3. `data/output/intents_utterances.json` has one entry per prepared question; `prep_report.md` counts reconcile with the 52 active rows minus excluded rows.
4. Manual review of flagged paraphrases and a sample of 10 paraphrase sets by the owner.

## Out of scope

Voiceflow import, Voiceflow intent/KB formatting, the safety service, and any rewriting of answer text. Phase 3 consumes `intents_utterances.json`.

## Open questions for the owner

1. **Region for the bot:** the default active set is the 52 `Unspecified` rows, which are not confirmed US. Which region should Phase 2 and the bot use?
2. **Where to run the models:** (a) on your own machine with Python 3.8-3.11, using the scripts here; (b) in this cloud session, which needs `huggingface.co`, its download hosts and NLTK data hosts allowed and a Python 3.10/3.11 interpreter; or (c) write the scripts and tests now, run later.
3. **Commit the outputs?** `Chat_intent.csv`, `paraphrased.json` and `intents_utterances.json` derive from data of unknown license and a model whose terms are unchecked. Default proposal: commit them like Phase 1's CSVs, with the same UNVERIFIED caveat.
4. **Pinned upstream commit:** `b0d14abeed896d7805ba12e570da7088d3a16853` (2025-08-18). Use it, or a different one?
