# One-command shortcuts for local work. Needs bash, git, curl, python3 and
# either uv or python3.11. On Windows use WSL or Git Bash.
PY ?= python3

.PHONY: help check validate test setup intents rebuild-data docs-md views

help:
	@echo "make check         validate the data and run the tests"
	@echo "make validate      check data/input CSVs"
	@echo "make test          run data/tools/tests"
	@echo "make setup         clone upstream (pinned) + venv + NLTK data, outside this repo"
	@echo "make intents       run intent generation and write data/output/"
	@echo "make rebuild-data  rebuild data/input from data/raw/Mental_Health_FAQ.csv"
	@echo "make views         build short and chunked views of each answer (data/output/)"
	@echo "make docs-md       regenerate the .md copy of every Word document in docs/"

check: validate test

validate:
	$(PY) data/input/validate.py
	$(PY) data/input/validate.py data/input/source_qa_active.csv data/input/DNA.csv

test:
	$(PY) -m pytest -q data/tools/tests

setup:
	bash data/tools/setup_upstream.sh

intents:
	bash data/tools/run_intent_generation.sh

rebuild-data:
	@test -f data/raw/Mental_Health_FAQ.csv || { echo "Put your copy of the FAQ at data/raw/Mental_Health_FAQ.csv first (gitignored)."; exit 1; }
	$(PY) data/tools/build_source_qa.py data/raw/Mental_Health_FAQ.csv
	$(PY) data/input/validate.py

docs-md:
	$(PY) docs/tools/docx_to_md.py

views:
	$(PY) data/tools/build_answer_views.py
