"""
Extracts raw text from a PDF file.
Uses PyMuPDF (fitz) which is fast and handles most academic PDF layouts well.
"""

import fitz  # PyMuPDF


def extract_text_from_pdf(file_path: str) -> str:
    """Returns the full raw text content of a PDF."""
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def extract_title(file_path: str) -> str:
    """Best-effort guess at the paper title: first non-empty line of page 1."""
    with fitz.open(file_path) as doc:
        if len(doc) == 0:
            return "Untitled"
        first_page_text = doc[0].get_text()
    for line in first_page_text.split("\n"):
        line = line.strip()
        if len(line) > 8:  # skip empty/short junk lines
            return line[:200]
    return "Untitled"
