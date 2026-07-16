# Project Notes (for report / viva prep)

## Architecture Overview

```
Streamlit Frontend  --HTTP-->  FastAPI Backend  --SQL-->  SQLite/Postgres DB
                                     |
                                     +--> PyMuPDF (PDF text extraction)
                                     +--> Rule-based section splitter
                                     +--> LLM API (Groq / Gemini) for
                                          summarization & reasoning tasks
```

## Module-by-Module Explanation

### `backend/app/core/pdf_parser.py`
Extracts raw text from uploaded PDFs using PyMuPDF. Also makes a best-effort
guess at the paper's title from the first page.

### `backend/app/core/section_extractor.py`
Splits raw paper text into labeled sections (Abstract, Methodology, Results,
Limitations, Conclusion, etc.) using heading-pattern matching. This is
deliberately **rule-based, not LLM-based** — it's fast, deterministic, and
works without any API key. Trade-off: papers with unusual heading formats
(or no clear headings) fall back to a single `full_text` bucket.

### `backend/app/core/llm_client.py`
A single function, `call_llm(prompt)`, that routes to Groq, Gemini, or an
offline placeholder depending on config. This abstraction means swapping
providers later doesn't require touching any route or business logic —
only this one file.

### `backend/app/core/prompts/`
Each file is a prompt template for one task: methodology extraction,
limitation extraction, cross-paper comparison, and research gap suggestion.
Keeping prompts in separate files makes them easy to iterate on and cite in
a report (e.g., "see Appendix: Prompt Templates").

### `backend/app/db/models.py`
SQLAlchemy ORM models for: `papers`, `authors`, `sections`, `summaries`,
`citations`. A many-to-many table (`paper_authors`) links papers and authors.

### `backend/app/api/`
FastAPI route modules, one per feature area:
- `routes_upload.py` — handles PDF upload → parse → store
- `routes_papers.py` — list/view papers
- `routes_compare.py` — generates (or reuses cached) summaries, then asks the
  LLM to compare them
- `routes_gaps.py` — reuses the same summaries to suggest research directions
- `routes_export.py` — builds Word/Excel literature review tables

### `streamlit_app/`
Four pages (Upload, Compare, Gap Finder, Export), each calling the backend
API via `utils/api_calls.py`. Kept deliberately simple — one responsibility
per page — for a clean demo flow.

## Design Decisions Worth Mentioning in Your Report

1. **Offline-safe by default**: the app runs and is fully demoable with zero
   API keys configured. LLM-dependent outputs are clearly labeled as
   "OFFLINE MODE" placeholders rather than crashing. This was a deliberate
   reliability choice.
2. **Caching of summaries**: methodology/limitation summaries are generated
   once per paper and stored in the `summaries` table, so re-running
   Compare or Gap Finder on the same papers doesn't re-call the LLM
   unnecessarily (saves free-tier quota, faster response).
3. **SQLite by default, Postgres-ready**: avoids requiring students to set up
   a database server just to run the project, while still being a one-line
   config change to move to Supabase/Postgres for production-style scaling.
4. **Honest framing of "research gaps"**: presented as heuristic suggestions,
   not a guarantee — this anticipates a natural examiner question ("how do
   you know these are real gaps?") with a defensible answer.

## Known Limitations (good to state proactively)

- Section detection depends on standard heading names; heavily non-standard
  paper formats may not split cleanly.
- Citation extraction (`citations` table) is scaffolded in the DB schema but
  not yet auto-populated from reference lists — a good "future work" item to
  mention if asked about the citation-aware comparison feature.
- Research gap suggestions are only as good as the papers uploaded — the tool
  cannot verify novelty against the full body of published literature.
