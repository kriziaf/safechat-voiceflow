# Working on this project locally

Everything built so far runs on a normal laptop. No GPU, no Hugging Face access and no Voiceflow account are needed yet.

## One-time setup

```bash
git clone --branch claude/sharp-brown-l48lom https://github.com/kriziaf/safechat-voiceflow
cd safechat-voiceflow
pip install pytest        # or: uv pip install pytest
```

You need git, curl, python3 (3.9+) and either [`uv`](https://docs.astral.sh/uv/) or Python 3.11 with `venv`. Windows: use WSL or Git Bash (the scripts are bash). Upstream and its Python environment are created next to the repo, not inside it.

## Everyday tasks

| Task | Command |
|---|---|
| Validate the data and run the tests | `make check` |
| Set up the pinned upstream clone, venv and NLTK data | `make setup` |
| Run intent generation (writes `data/output/`) | `make intents` |
| Rebuild the CSVs from the raw FAQ | `make rebuild-data` |
| Regenerate the Markdown copies of the Word docs | `make docs-md` |
| Build short and chunked views of each answer | `make views` |
| Check bot replies for wrong source, truncation or changed text | `python data/tools/check_replies.py replies.txt` |

`make help` lists them. Without `make`, each target maps to a command in the `Makefile`.

## Changing the data

- **Edit the active set:** change `EXCLUDE_FROM_ACTIVE` or the region rules in `data/tools/build_source_qa.py`, then `make rebuild-data` and `make intents`. Do not hand-edit the generated CSVs.
- **Raw FAQ:** `make rebuild-data` needs your copy at `data/raw/Mental_Health_FAQ.csv`. That folder is gitignored because the file's license is unknown.
- **Commit what changed:** `data/input/*`, `data/output/*` and any script or doc edits.

## Rules to keep

- Do not copy upstream (`ai4society/trustworthy-chatbot`) code into this repo; it has no license. Run its scripts from the separate clone only.
- Every `Source` stays `UNVERIFIED` until you add a real citation.
- The data is not medical advice and not a crisis service; the suicide question stays in `DNA.csv`.

## Using Claude Code locally

Run `claude` inside the repo. `CLAUDE.md` tells it these rules and the commands above, so a local session behaves like this one. The Phase 2 spec is `docs/specs/phase-2-offline-prep.md`.

## Still to come

- **Phase 3 (Voiceflow):** needs a Voiceflow account and the knowledge-base import. Spec not written yet.
- **Paraphrasing (only if matching is weak):** the upstream T5 route needs Python 3.8-3.11 with `torch==2.1.0` and `transformers==4.34.1` and a Hugging Face model download (about 1 GB). Run that on your machine, which has no network block.
