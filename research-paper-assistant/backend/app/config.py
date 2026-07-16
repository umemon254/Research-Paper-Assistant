import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ---- Anchor all paths to this file's location, NOT the current working
# directory. This avoids "file not found" / "unable to open database" errors
# that happen when uvicorn is launched from a different folder (IDE run
# configs, Docker, different terminal cwd, etc.) ----
APP_DIR = Path(__file__).resolve().parent          # backend/app
BACKEND_DIR = APP_DIR.parent                        # backend
PROJECT_ROOT = BACKEND_DIR.parent                   # project root

# ---- LLM API Keys (get free keys from console.groq.com or ai.google.dev) ----
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Which provider to use: "groq" or "gemini" or "none" (offline/demo mode)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")

# ---- Database ----
# Default: local SQLite file at backend/research_assistant.db, zero setup required.
# To use Supabase/Postgres instead, set DATABASE_URL in .env, e.g.:
# postgresql://user:password@host:port/dbname
# NOTE: uses "os.getenv(X) or default" (not the 2-arg form) so that a blank
# line like "DATABASE_URL=" in .env correctly falls back to the default,
# instead of resolving to an empty string.
_default_sqlite_path = (BACKEND_DIR / "research_assistant.db").as_posix()
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{_default_sqlite_path}"

# ---- File storage ----
UPLOAD_DIR = os.getenv("UPLOAD_DIR") or str(PROJECT_ROOT / "uploaded_pdfs")

# ---- Export storage (Word/Excel literature review tables) ----
EXPORT_DIR = os.getenv("EXPORT_DIR") or str(BACKEND_DIR / "exports")
