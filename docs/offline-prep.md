# Running the offline preparation

Phase 2 step 1 (intent generation). See `docs/specs/phase-2-offline-prep.md` for the plan and why paraphrasing is deferred.

## Run

```bash
bash data/tools/setup_upstream.sh          # clone upstream outside this repo, pinned; venv; NLTK data
bash data/tools/run_intent_generation.sh   # preflight, run extract_intent.py, copy output, check
python -m pytest data/tools/tests
```

Both scripts accept the upstream clone path as an argument (default: `../trustworthy-chatbot` next to this repo).

## Requirements

- git, curl, and either `uv` or `python3.11` with `venv`.
- Access to `raw.githubusercontent.com` (NLTK data) and PyPI.
- No Hugging Face access and no model download for this step.

## Notes

- Upstream has no license file. Nothing from it is copied here; the clone stays outside the repo and is restored to a clean state after each run.
- Upstream's script prints NLTK download errors ("refusing a proxied fetch") when run behind an HTTPS proxy. They are harmless here because `setup_upstream.sh` already placed the data and `run_intent_generation.sh` sets `NLTK_DATA`.
- Outputs (`data/output/Chat_intent.csv`, `prep_report.md`) inherit Phase 1's caveat: sources are `UNVERIFIED`.
- The venv (`nltk`, `pandas<3`) is for the intent step only. The paraphraser's heavier pins (`torch==2.1.0`, `transformers==4.34.1`) are not installed.
