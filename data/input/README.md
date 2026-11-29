# Input data (Plan B, Phase 1)

> **Information only. Not medical advice and not a crisis service.** The content in this folder is unverified, and much of it is written for British Columbia, Canada.

Source: the Mental Health FAQ file (98 questions and answers), provided by the repository owner and stated to be the Kaggle dataset [`narendrageek/mental-health-faq-for-chatbot`](https://www.kaggle.com/datasets/narendrageek/mental-health-faq-for-chatbot). The Kaggle page could not be opened from the build environment, so the file's publisher, license and stated origin have not been checked.

## Files

| File | Contents |
|---|---|
| `source_qa.csv` | All answerable rows (97): `Question`, `Answer`, `Source`, `Region`, `Question_ID`. Text is verbatim from the file. |
| `source_qa_active.csv` | The rows whose `Region` matches the chosen region (default `Unspecified`, 50 rows: the 52 `Unspecified` rows minus two near-duplicates the owner chose to drop). This is the input for Phase 2 and the bot. |
| `DNA.csv` | Do-not-answer questions (`Questions`). Contains the suicide question from the dataset plus `EXAMPLE:` rows to replace. |
| `review_flags.csv` | Rows a person should review: region terms, personal-medication questions, phone numbers, long answers, repaired encoding. |

### Columns

| Column | Meaning |
|---|---|
| `Question`, `Answer` | Verbatim from the file (see "Changes made to the text"). |
| `Source` | `UNVERIFIED: Kaggle narendrageek/mental-health-faq-for-chatbot (owner-provided file), Question_ID <id>`. Carried into the Voiceflow knowledge base as metadata (B4-C1). Replace with a real citation per answer once known. |
| `Region` | `BC/Canada`, `Other non-US` or `Unspecified` (see below). Also intended as KB metadata. |
| `Question_ID` | The ID from the original file, for traceability. |

## Region: the data is not generic

The file is not written for all countries. 45 of the 97 answerable rows mention British Columbia or Canadian resources (phone numbers, health insurance and drug-coverage programs, `.ca` sites, Canadian cannabis law). Those are tagged `BC/Canada` and kept in `source_qa.csv`; nothing is deleted.

`Region` comes from a keyword rule in `data/tools/build_source_qa.py`. It is a heuristic: a generic answer with one BC link is tagged `BC/Canada`, and non-US content without a keyword is missed. **`Unspecified` does not mean confirmed US.** Review the `Region` column and `review_flags.csv` before relying on it.

**Default audience: US (owner decision).** `source_qa_active.csv` holds the `Unspecified` rows (50 of 52) and is treated as the US set, but that is an assumption, not a verification. The rows carry no US marker beyond not matching the non-US keywords.

Choose a different active set with `--region`, for example for a BC bot:

```bash
python data/tools/build_source_qa.py data/raw/Mental_Health_FAQ.csv --region BC/Canada
```

## Crisis handling

The one suicide/self-harm question is routed to `DNA.csv` instead of being answered, because its answer gives BC phone numbers and "call 911". A crisis response for the US audience has to be written by the owner or a clinician (for example pointing to the US 988 Suicide & Crisis Lifeline and 911; confirm current details before use). It is not included here.

## Changes made to the text

Only mojibake repair: 4 answers had UTF-8 punctuation decoded as cp1252 (for example an apostrophe appearing as three odd characters). They are fixed; a script check confirms exactly those 4 answers differ from the input. Nothing else is reworded.

## Rebuild and validate

Put your copy of the file at `data/raw/Mental_Health_FAQ.csv` (gitignored; its license is unknown), then:

```bash
python data/tools/build_source_qa.py data/raw/Mental_Health_FAQ.csv
python data/input/validate.py
```

`validate.py` checks headers, empty cells, duplicate questions, `Region` values and the DNA format. Rows whose `Source` starts with `UNVERIFIED` pass with a warning count so the gap stays visible.

## Known issues to review

- Near-duplicate questions: the owner kept Question_ID 1155199 ("If I become involved in treatment, what do I need to know?"), so 1259439 is left out of the active set. The owner also kept Question_ID 2553795 ("How can I find a mental health professional right for my child or myself?") and Question_ID 1030153 is left out of the active set (it stays in `source_qa.csv` and is listed in `review_flags.csv`). Neither exclusion deletes anything: both rows stay in `source_qa.csv` and are listed in `review_flags.csv`.
- 32 answers are over 2,000 characters (the longest is about 8,500). Plan for KB chunking in Phase 3 and for extractive summaries (B6-C4).
- 12 questions touch medication, drugs, cannabis, vaping or alcohol. They are informational in the file, but a person should confirm none gives personal medical advice.
- Greetings and farewells belong in the Voiceflow build phase, not in these CSVs.
- Intent generation and paraphrasing use the upstream SafeChat scripts from a local clone (see the root README).
