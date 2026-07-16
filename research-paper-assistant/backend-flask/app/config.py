import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Anchor all paths to this file's location, not the current working
# directory, so the app works no matter which folder you launch it from.
APP_DIR = Path(__file__).resolve().parent            # backend-flask/app
BACKEND_DIR = APP_DIR.parent                          # backend-flask
PROJECT_ROOT = BACKEND_DIR.parent                     # project root

# ---- LLM API Keys ----
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")   # "groq", "gemini", "deepseek", or "none"

# ---- Database (relational metadata: papers, sections, summaries) ----
_default_sqlite_path = (BACKEND_DIR / "research_assistant.db").as_posix()
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{_default_sqlite_path}"

# ---- Vector database (ChromaDB, local persistent, zero setup) ----
VECTOR_DB_DIR = os.getenv("VECTOR_DB_DIR") or str(BACKEND_DIR / "vector_store")

# ---- File storage ----
UPLOAD_DIR = os.getenv("UPLOAD_DIR") or str(PROJECT_ROOT / "uploaded_pdfs")
EXPORT_DIR = os.getenv("EXPORT_DIR") or str(BACKEND_DIR / "exports")

# ---- Optional: citation count lookup via Semantic Scholar (no key required) ----
ENABLE_CITATION_LOOKUP = os.getenv("ENABLE_CITATION_LOOKUP", "true").lower() == "true"

# ---- Max size for PDFs fetched from a URL (bytes) ----
MAX_LINK_PDF_BYTES = int(os.getenv("MAX_LINK_PDF_BYTES", str(50 * 1024 * 1024)))  # 50 MB
