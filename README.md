# SafeChat on Voiceflow

An experimental adaptation of the **SafeChat** architecture that uses [Voiceflow](https://www.voiceflow.com/) as the chatbot runtime instead of Rasa.

## Fork notice

This project is a fork-in-spirit of **[ai4society/trustworthy-chatbot](https://github.com/ai4society/trustworthy-chatbot)**, the open-source implementation of SafeChat. It is a separate repository, owned and maintained independently, created to test a new Voiceflow-based template. It is not affiliated with or endorsed by the original authors.

- The SafeChat architecture, component design and original code belong to the original authors.
- **No upstream code has been copied into this repository.** At the time of writing, the upstream repository shows no LICENSE file, so this repo contains only new documentation and Voiceflow-specific work. If a license is added upstream, this notice will be revisited before any upstream code is reused.
- Anything that needs upstream scripts (for example `extract_intent.py` and `paraphraser.py`) should be run from a local clone of the original repository.

## Attribution and citation

If you use this work, please credit the original SafeChat project:

> Bharath Muppasani, Kausik Lakkaraju, Nitin Gupta, Vansh Nagpal, Sara Rae Jones, and Biplav Srivastava. 2024. *SafeChat: A Framework for Building Trustworthy Collaborative Assistants (Github).* https://github.com/ai4society/trustworthy-chatbot

The upstream README lists related publications, including work on ElectionBot-SC.

## Goal

Keep all planned SafeChat assets and swap only the runtime:

| SafeChat component | Plan in this repo |
|---|---|
| B1 Database | Trusted source CSV with Question, Answer and Source columns |
| B2 Intent Generator | Upstream `extract_intent.py`, run offline |
| B3 Paraphraser | Upstream `paraphraser.py` (T5), run offline |
| B4 Response Generator | Voiceflow responses |
| B4-C1 Provenance Tracker | Source column carried into Voiceflow knowledge base metadata |
| B5 Sentiment, abusive language, sensitive information | Small external service called from Voiceflow API or Function steps |
| B6-C4 Extractive Summaries | External service, same pattern |
| B6-C3 Logging | Voiceflow transcripts |
| B6-C7 Do-not-answer | `DNA.csv` list mapped to deflection paths |
| Channels and Alexa | To be tested; Voiceflow Conversations API as fallback |

## Workflow

**Build time (offline):** source CSV, then intent generator, then paraphraser, then import to Voiceflow (intents and knowledge base table), plus the DNA list.

**Runtime (Voiceflow):** user message, then safety checks, then intent match with DNA check. The flow then branches to either deflect or refuse, or a grounded answer from the knowledge base. Both end in a reply with a source link, then logging and feedback.

## Status

Early planning. **Phase 1 (data) is in progress:** `data/input/` holds the Mental Health FAQ (98 questions, provided by the owner and stated to be the Kaggle dataset `narendrageek/mental-health-faq-for-chatbot`) as `source_qa.csv` (97 answerable rows, tagged by `Region`), a 50-row `source_qa_active.csv`, and `DNA.csv`. Every `Source` is `UNVERIFIED`. About half the rows are written for British Columbia, Canada, so the data is not generic across countries. This is not medical advice and not a crisis service. See [`data/input/README.md`](data/input/README.md). To work on this locally, see [`docs/local-setup.md`](docs/local-setup.md). For the high-level plan (principles, assets, implementation guide), see `docs/SafeChat_Voiceflow_Project_Plan.docx`. For how the bot should sound (voice, tone and message drafts), see `docs/Safe_Chats_Voice_and_Tone_Guide.docx`. Each Word document has a Markdown copy next to it (`make docs-md` regenerates them).

Open questions to test:

- Whether generated intents and paraphrases can be bulk-imported into Voiceflow from a file, or need the API.
- Whether Voiceflow has a native Alexa channel.
- How to carry the Source column through knowledge base retrieval so every answer links to its source.

## Planned structure

```
data/        input CSVs (source Q&A, DNA list)
services/    safety classifier and summarizer service
voiceflow/   exported project and notes
docs/        plan and executive summary
```

## License

To be decided by the repository owner. Choose one before accepting contributions.
