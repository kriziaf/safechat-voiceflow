# safechat-voiceflow

SafeChat architecture on Voiceflow instead of Rasa. Plan docs: `docs/specs/`. Local workflow: `docs/local-setup.md`.

## Commands
- `make check`: validate the CSVs and run tests (run before every commit)
- `make setup`, `make intents`: upstream clone + intent generation (Phase 2)
- `make rebuild-data`: rebuild `data/input/` from `data/raw/Mental_Health_FAQ.csv`

## Rules
- Never copy or modify upstream `ai4society/trustworthy-chatbot` code (no license). Run it only from the separate pinned clone created by `data/tools/setup_upstream.sh`.
- Generated files in `data/input/` and `data/output/` come from the scripts in `data/tools/`; change the script or its rules, then regenerate. Do not hand-edit them.
- Keep dataset text verbatim. `Source` is `UNVERIFIED` until a real citation exists. `Region` "Unspecified" is not confirmed US.
- Health and crisis content: information only. Do not write crisis or medical advice wording; the owner or a clinician supplies it.
- `data/raw/` is gitignored (unknown license); never commit it.
- Bot-written text (greeting, source line, no-answer, errors, feedback) follows `docs/Safe_Chats_Voice_and_Tone_Guide.docx`. Source answers stay verbatim. Decline and crisis wording is supplied by the owner or a clinician; leave it as a placeholder.
