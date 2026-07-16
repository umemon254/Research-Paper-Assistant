"""
Extracts paper metadata (title, authors, year) heuristically from the first
page of a PDF using regex/positional rules - no LLM call needed, so it's
fast, free, and works offline.

Optionally looks up citation count via the Semantic Scholar Graph API
(https://api.semanticscholar.org) using the extracted title. This is a
public, free, no-API-key-required endpoint, but it depends on internet
access and Semantic Scholar's uptime - so every call here is wrapped in a
try/except and returns None on any failure rather than raising, since a
missing citation count should never block the rest of the pipeline.
"""

import re
import requests
from app.config import ENABLE_CITATION_LOOKUP

YEAR_PATTERN = re.compile(r"\b(19|20)\d{2}\b")

# Lines that are almost certainly NOT the title (common header junk)
SKIP_TITLE_PATTERNS = [
    r"^\d+$",
    r"^page \d+",
    r"^arxiv:",
    r"^doi:",
    r"^https?://",
    r"^©",
    r"^copyright",
]


def extract_title(first_page_text: str) -> str:
    for line in first_page_text.split("\n"):
        line = line.strip()
        if len(line) < 8:
            continue
        if any(re.match(p, line, re.IGNORECASE) for p in SKIP_TITLE_PATTERNS):
            continue
        return line[:250]
    return "Untitled"


def extract_year(first_page_text: str) -> int | None:
    matches = YEAR_PATTERN.findall(first_page_text)
    # findall with a group returns the group, not the full match - re-search properly
    full_matches = YEAR_PATTERN.finditer(first_page_text[:1500])  # year usually appears early
    years = [int(m.group(0)) for m in full_matches]
    if years:
        return years[0]
    return None


def extract_authors(first_page_text: str, title: str) -> str | None:
    """
    Best-effort: authors are often the non-empty line(s) immediately after
    the title on the first page, before the abstract. This is heuristic and
    will not be reliable for every PDF layout - flagged clearly in the UI.
    """
    lines = [l.strip() for l in first_page_text.split("\n") if l.strip()]
    try:
        title_idx = lines.index(title.strip())
    except ValueError:
        return None

    for line in lines[title_idx + 1: title_idx + 4]:
        lower = line.lower()
        if "abstract" in lower or len(line) < 4:
            break
        # Author lines are usually shortish and don't end in a period like a sentence
        if len(line) < 200 and not line.endswith("."):
            return line[:300]
    return None


def lookup_citation_count(title: str) -> dict | None:
    """
    Queries the Semantic Scholar Graph API for a paper matching the given
    title. Returns {"citation_count": int, "year": int} on success, or None
    on any failure (network error, no match, rate limit, timeout) - this is
    intentionally best-effort and must never raise.
    """
    if not ENABLE_CITATION_LOOKUP or not title or title == "Untitled":
        return None

    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {"query": title, "fields": "title,year,citationCount", "limit": 1}

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            return None
        data = resp.json()
        results = data.get("data", [])
        if not results:
            return None
        top = results[0]
        return {
            "citation_count": top.get("citationCount"),
            "year": top.get("year"),
        }
    except Exception:
        # Network unreachable, timeout, rate-limited, malformed response, etc.
        # Citation count is a nice-to-have, never block the pipeline on it.
        return None
