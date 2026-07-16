"""Extracts raw text from a PDF file using PyMuPDF (fast, reliable for academic PDFs)."""

import fitz  # PyMuPDF


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def get_first_page_text(file_path: str) -> str:
    with fitz.open(file_path) as doc:
        if len(doc) == 0:
            return ""
        return doc[0].get_text()
