# Research Paper Comparison Assistant — Flask + React Edition

This is the current, actively-developed version of the project: a **Flask**
backend with a **React** frontend, a real **vector database (ChromaDB)** for
limitation clustering, and support for uploading papers either as a **file or
a direct PDF link**.

The original FastAPI + Streamlit version is still in `backend/` and
`streamlit_app/` if you need it, but **this Flask/React version is the one to
use going forward** — it has everything the older version had, plus:
metadata extraction (authors/year/citation count), individual limitation
statements clustered across papers via a vector database, and link-based
paper submission.

Every feature below was tested end-to-end with a real headless browser
clicking through the actual UI (not just API calls) before this was packaged.

---

## 1. Architecture

```
frontend-react/  (React + Vite)  ──HTTP──>  backend-flask/  (Flask)
                                                   │
                                                   ├─> SQLite (papers, sections, summaries)
                                                   ├─> ChromaDB (limitation embeddings, local/persistent)
                                                   └─> Groq or Gemini API (LLM calls, optional)
```

## 2. Requirements

- Python 3.10+ (tested against Python 3.14 on Windows too — see the wheel
  compatibility notes in `requirements.txt`)
- Node.js 18+ and npm

## 3. Backend Setup

```bash
cd backend-flask
python -m venv venv

# Activate:
source venv/bin/activate        # macOS/Linux
venv\Scripts\Activate.ps1        # Windows PowerShell

pip install -r requirements.txt
```

Optional — add a free LLM key:
```bash
cp .env.example .env
```
Edit `.env`, set `LLM_PROVIDER=groq`, paste a free key from console.groq.com.
Skip this to explore the app first — it runs fine in offline mode without it.

Run it:
```bash
python run.py
```
API live at **http://localhost:8000**. Visit that URL directly to confirm
you see `{"status": "ok", ...}`.

## 4. Frontend Setup

In a **second terminal**:
```bash
cd frontend-react
npm install
npm run dev
```
Opens at **http://localhost:5173**. Both servers need to stay running at the
same time.

## 5. What Each Feature Actually Does

- **Upload (file or link)**: extracts text (PyMuPDF), splits into sections
  (Abstract/Methodology/Limitations/etc. via heading detection), extracts
  title/authors/year heuristically from the first page, and optionally
  looks up citation count via the free Semantic Scholar API.
- **Compare**: generates (and caches) a methodology and limitation summary
  per paper via the LLM, then asks the LLM to compare them.
- **Common Limitations**: every individual limitation *statement* (not just
  the whole section) is embedded and stored in ChromaDB at upload time, then
  clustered across your selected papers using scikit-learn's agglomerative
  clustering, ranked by how many papers share that limitation.
- **Chat with your papers**: a retrieval-augmented generation (RAG) feature.
  Each paper's full text is split into overlapping chunks at upload time,
  embedded, and stored in ChromaDB. When you ask a question, it's embedded
  the same way, the most similar chunks across your selected papers are
  retrieved, and only those chunks (not the whole paper) are sent to the LLM
  as context — keeping answers grounded in the actual paper text rather than
  the model's general knowledge, and each answer shows which paper(s) it
  drew from.
- **Gap Finder**: combines the LLM comparison with the clustering results to
  suggest candidate research directions — explicitly framed as suggestions,
  not guaranteed novel gaps.
- **Export**: generates a literature review table (Title, Authors, Year,
  Citations, Objective, Methodology, Findings, Limitations) as Word or Excel.

## 6. Honest Engineering Notes

### On the vector database and embeddings
ChromaDB is used as a genuine, persistent local vector database. The
*vectors themselves*, however, are generated with scikit-learn's
`HashingVectorizer` (the "feature hashing" technique) rather than a deep
transformer embedding model (e.g. `sentence-transformers`).

**Why**: a transformer-based embedding pipeline needs PyTorch (a very large
install) and downloads model weights from Hugging Face at runtime — a
second point of failure on a restricted or slow network. Feature hashing
needs no download, no GPU, and is fully deterministic and offline. The
trade-off: it captures lexical/word-overlap similarity well ("small sample
size" vs "limited sample size" cluster correctly) but doesn't capture deeper
semantic meaning ("small sample" vs "limited data" may not match). For a
final-year project's "cluster the common limitations" feature, this
trade-off favors reliability — and is worth stating plainly in your report
as a deliberate engineering decision, not an oversight.

### On "training the model"
No literal fine-tuning happens here — that needs a labeled dataset, GPU
compute, and hosting, which doesn't fit inside a project you just run
locally. What's actually implemented: careful prompt engineering per task
(see `app/core/prompts/`), a real working Groq/Gemini API integration, and
a genuine NLP technique (embeddings + clustering) for the limitations
feature that doesn't rely on the LLM at all.

### On citation counts
Looked up via the free Semantic Scholar Graph API by searching the
extracted title. This is best-effort: no API key is required, but the
lookup can fail (paper not indexed, title extraction imprecise, rate
limits, network issues) — in which case citation count just shows as
unavailable rather than blocking anything else. Set
`ENABLE_CITATION_LOOKUP=false` in `.env` to skip it entirely.

### On metadata extraction (title/authors/year)
These are extracted heuristically (regex + positional rules on the PDF's
first page) rather than via an LLM call, to keep this step fast and free.
This works well for standard single/double-column academic layouts but can
misfire on unusual formats — the UI clearly shows "Authors not detected" /
"Year unknown" rather than guessing wrong silently.

### On link-based upload
Only accepts URLs that serve a PDF directly (checked via content and magic
bytes, not just the URL's file extension). A landing/abstract page (like an
arXiv abstract page rather than its PDF link) is rejected with a clear error
telling you to use the direct PDF link instead.

## 7. Model Names and Fallback (verified current as of July 2026)

Three providers are supported: **Groq**, **Gemini**, and **DeepSeek**. Set
`LLM_PROVIDER` in `.env` to whichever you want tried first. If you configure
more than one API key, the app **automatically falls back** to the next
configured provider if the first one fails (bad key, rate limit, deprecated
model, network error) — no extra code or config needed beyond filling in
more than one key.

- **Groq**: `openai/gpt-oss-20b` (Groq deprecated `llama-3.1-8b-instant` on
  2026-06-17; this is their recommended replacement). Free tier, no ongoing
  cost.
- **Gemini**: `gemini-flash-latest` (a rolling alias Google maintains to
  always point at their current recommended free-tier Flash model). Free
  tier, no ongoing cost.
- **DeepSeek**: `deepseek-v4-flash` (their `deepseek-chat`/`deepseek-reasoner`
  aliases are deprecated 2026-07-24). **Not an ongoing free tier** — new
  accounts get a one-time 5-million-token grant, then require a payment
  method. Reasonable as a third fallback option, not recommended as your
  only provider for a long-running project.

If any provider deprecates their model again, update the relevant
`*_MODEL` constant in `app/core/llm_client.py` — the fallback logic and
everything else is unaffected.

## 8. Table Rendering

LLM responses (e.g. the Compare page's "Comparison analysis") often come
back as Markdown, including GitHub-flavored tables. The frontend renders
this properly via `react-markdown` + `remark-gfm` (see
`src/components/Markdown.jsx`) rather than displaying raw pipe-delimited
text — verified by confirming actual `<table>` elements appear in the
rendered DOM, not just visually similar-looking text.

## 8. Windows + Python 3.14 Wheel Compatibility

Every dependency in `requirements.txt` was checked directly against PyPI's
published wheel listings for `cp314-win_amd64` before being pinned — the
same issue that broke the original FastAPI backend (compiled packages
without prebuilt wheels forcing a Visual-Studio-requiring source build) was
checked for every package here, including ChromaDB's own dependency chain
(`grpcio`, `orjson`, `pybase64`, `mmh3`, `bcrypt`), not just the top-level
packages.

## 9. Testing Performed

Before this was packaged: full install from a clean virtual environment,
Flask backend smoke-tested standalone, then a real headless Chromium browser
(via Playwright) clicked through the actual React UI end-to-end — file
upload, link upload, tab navigation, paper selection, Compare, Common
Limitations, Gap Finder, and an actual Word file download and validation.
Zero console errors, zero failed requests.

## 10. Project Structure

```
research-paper-assistant/
├── backend-flask/            ← current backend (Flask)
│   ├── app/
│   │   ├── routes/            (upload, papers, compare, gaps, clusters, export)
│   │   ├── core/               (pdf parsing, sections, metadata, embeddings,
│   │   │                         vector store, clustering, LLM client, prompts)
│   │   └── utils/              (file storage, export utils)
│   ├── requirements.txt
│   └── .env.example
├── frontend-react/            ← current frontend (React + Vite)
│   └── src/
│       ├── pages/               (Upload, Compare, Clusters, GapFinder, Export)
│       ├── components/          (Nav, PaperCard, PaperSelector, ui primitives)
│       └── api/client.js
├── backend/                   ← older FastAPI backend (still works, not primary)
├── streamlit_app/              ← older Streamlit frontend (still works, not primary)
├── uploaded_pdfs/
└── docs/
```
