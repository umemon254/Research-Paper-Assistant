# Research Paper Comparison Assistant

A tool for students to upload multiple academic papers and:
- Compare methodology across papers
- Extract and cluster common limitations
- Get candidate research gap suggestions
- Export a literature review matrix (Word/Excel)

Tested end-to-end and confirmed working, including in **offline mode** (no API
key required to run and explore the app — LLM steps just return a clearly
labeled placeholder until you add a free key).

---

## 1. Requirements

- Python 3.10+
- pip

No database server, no Docker, no paid API needed to get started.

---

## 2. Backend Setup

```bash
cd backend
python -m venv venv

# Activate:
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

### Configure environment (optional but recommended)

```bash
cp .env.example .env
```

Open `.env` and optionally add a free API key:
- Groq (fast, free tier): https://console.groq.com
- Gemini (free tier): https://aistudio.google.com/app/apikey

Set `LLM_PROVIDER=groq` or `LLM_PROVIDER=gemini` accordingly.
If you skip this, the app still runs fully — LLM-dependent features
(comparison text, gap suggestions) will show an "OFFLINE MODE" placeholder
instead of AI-generated text, but every other feature (upload, section
detection, export) works normally.

### Run the backend

```bash
uvicorn app.main:app --reload
```

API will be live at: **http://localhost:8000**
Interactive API docs (Swagger UI): **http://localhost:8000/docs**

---

## 3. Frontend Setup (Streamlit)

Open a **second terminal**:

```bash
cd streamlit_app
pip install streamlit requests
streamlit run Home.py
```

Frontend will open at: **http://localhost:8501**

Make sure the backend (step 2) is running first — the frontend calls it directly.

---

## 4. How to Use

1. Go to the **Upload** page → upload 2+ PDF research papers
2. Go to the **Compare** page → select papers → click Compare
3. Go to the **Gap Finder** page → select papers → get candidate research directions
4. Go to the **Export** page → download a Word or Excel literature review table

---

## 5. Project Structure

```
research-paper-assistant/
├── backend/            # FastAPI app (API, DB models, PDF parsing, LLM logic)
├── streamlit_app/       # Streamlit frontend
├── uploaded_pdfs/       # Where uploaded PDFs are stored
└── docs/                # Space for your report/diagrams
```

See `docs/PROJECT_NOTES.md` for a full explanation of each module.

---

## 6. Database

Uses **SQLite by default** (`backend/research_assistant.db`) — created
automatically on first run, zero setup required.

To use Postgres/Supabase instead, set `DATABASE_URL` in `backend/.env`:
```
DATABASE_URL=postgresql://user:password@host:port/dbname
```
(Requires `psycopg2-binary` — add it to `requirements.txt` if you switch.)

---

## 7. A Note on "Fine-Tuning"

This project does **not** literally fine-tune an LLM — that would need a
labeled training dataset, GPU compute, and a hosting setup, which isn't
something that can live inside a zip file you just run. What's actually
implemented, which gets you the same practical result for this use case:

- **Careful prompt engineering** per task (methodology extraction, limitation
  extraction, comparison, gap-finding) — see `backend/app/core/prompts/`
- **A real, working LLM API integration** (Groq, free tier) with the current
  model verified as of July 2026 (`openai/gpt-oss-20b` — Groq deprecated the
  older `llama-3.1-8b-instant` model in June 2026, so this project uses their
  recommended replacement)
- **Gemini as a second option**, using Google's `gemini-flash-latest` rolling
  alias so it keeps working even as Google ships newer model versions

If your report specifically requires demonstrating fine-tuning, the honest
path is to do it separately on Google Colab (free GPU) with a small open
model (e.g. via `peft`/LoRA) — happy to write that script separately if you
need it, but it's a genuinely different piece of work from this app.

## 8. What Was Fixed From the Previous Version

- **Windows + Python 3.14 install failure**: `pymupdf==1.24.10` and the
  `pydantic-core` version pulled in by `pydantic==2.9.2` don't ship prebuilt
  Windows wheels for Python 3.14, so pip tried to compile them from source —
  which fails without Visual Studio's C++ build tools installed
  (`Unable to find Visual Studio`). Fixed by relaxing those two pins to
  minimum-version constraints (`pymupdf>=1.26.0`, `pydantic>=2.11.0`,
  `sqlalchemy>=2.0.36`), verified directly against PyPI's wheel listings to
  confirm the resolved versions (`pymupdf 1.28.0`, `pydantic-core 2.46.4`,
  `sqlalchemy 2.0.51`) all ship working `win_amd64` wheels for Python 3.14 —
  no compiler needed.
- **Groq model was outdated**: `llama-3.1-8b-instant` was deprecated by Groq
  on 2026-06-17 and would have returned errors. Updated to `openai/gpt-oss-20b`.
- **Gemini model was outdated**: `gemini-1.5-flash` is fully shut down.
  Updated to `gemini-flash-latest`.
- **Fragile relative paths**: the database, uploaded PDFs, and exported files
  used relative paths (`./research_assistant.db`, `../uploaded_pdfs`,
  `exports`) that broke if the server was launched from a different working
  directory. All paths are now anchored to the file's own location and
  verified to work regardless of where you run `uvicorn` from.
- **Blank `.env` values bug**: an empty `UPLOAD_DIR=` line in `.env` used to
  silently override the intended default with an empty string. Fixed.
- **Vague LLM errors**: a bad/expired API key used to surface a raw Python
  exception. Now returns a clear message telling you exactly what's wrong
  (401/403 auth error, 404 deprecated model, or connection failure) — tested
  live against Groq's real API with a deliberately invalid key to confirm.

## 9. Notes for Your Report/Viva

- Section extraction (Abstract/Methodology/Limitations/etc.) is done with
  rule-based heading detection — no LLM needed for this step, keeping it fast
  and reliable even for many papers.
- The "Research Gap Finder" intentionally frames output as **candidate
  directions worth investigating**, not guaranteed novel contributions —
  because a full literature search is needed to confirm real novelty. This is
  an honest framing to defend in a viva.
- The LLM client (`backend/app/core/llm_client.py`) is provider-agnostic — you
  can swap Groq/Gemini/OpenAI without touching any other code.
