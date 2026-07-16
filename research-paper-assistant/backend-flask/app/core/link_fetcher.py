"""
Downloads a PDF from a direct URL so users can submit a paper by link instead
of uploading a file. Only accepts URLs that actually serve a PDF (checked via
Content-Type and/or the file's magic bytes) - a landing page HTML URL (like
an arXiv abstract page rather than the PDF itself) is rejected with a clear
error rather than silently saving garbage.
"""

import os
import uuid
import requests
from app.config import UPLOAD_DIR, MAX_LINK_PDF_BYTES

os.makedirs(UPLOAD_DIR, exist_ok=True)


class LinkFetchError(Exception):
    pass


def fetch_pdf_from_url(url: str) -> str:
    try:
        resp = requests.get(url, timeout=20, stream=True, headers={"User-Agent": "Mozilla/5.0"})
    except requests.exceptions.RequestException as e:
        raise LinkFetchError(f"Could not reach that URL: {e}")

    if resp.status_code != 200:
        raise LinkFetchError(f"URL returned HTTP {resp.status_code}, expected 200.")

    content_type = resp.headers.get("Content-Type", "")
    looks_like_pdf_url = url.lower().endswith(".pdf")

    # Read up to the size limit, checking magic bytes as we go
    chunks = []
    total = 0
    for chunk in resp.iter_content(chunk_size=65536):
        total += len(chunk)
        if total > MAX_LINK_PDF_BYTES:
            raise LinkFetchError(
                f"File exceeds the {MAX_LINK_PDF_BYTES // (1024*1024)}MB limit for link uploads."
            )
        chunks.append(chunk)
    content = b"".join(chunks)

    is_pdf_magic = content[:5] == b"%PDF-"
    if not is_pdf_magic:
        if "pdf" in content_type.lower() or looks_like_pdf_url:
            raise LinkFetchError(
                "That URL looked like a PDF link but didn't return valid PDF content. "
                "It may be a landing/abstract page rather than a direct PDF link - try "
                "the 'download PDF' link directly instead."
            )
        raise LinkFetchError(
            "That URL did not return a PDF file. Make sure it's a direct link to the "
            "PDF itself, not a webpage that links to it."
        )

    filename = f"link_{uuid.uuid4().hex[:8]}.pdf"
    dest_path = os.path.join(UPLOAD_DIR, filename)
    with open(dest_path, "wb") as f:
        f.write(content)

    return dest_path
