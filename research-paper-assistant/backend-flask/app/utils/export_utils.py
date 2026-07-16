import os
from docx import Document
from openpyxl import Workbook
from app.config import EXPORT_DIR

os.makedirs(EXPORT_DIR, exist_ok=True)

HEADERS = ["Title", "Authors", "Year", "Citations", "Objective", "Methodology", "Findings", "Limitations"]


def _row_values(p: dict) -> list:
    return [
        p.get("title", ""),
        p.get("authors") or "N/A",
        p.get("year") or "N/A",
        p.get("citation_count") if p.get("citation_count") is not None else "N/A",
        p.get("objective", ""),
        p.get("methodology_summary", ""),
        p.get("findings", ""),
        p.get("limitation_summary", ""),
    ]


def export_to_word(papers_data: list, filename: str = "literature_review.docx") -> str:
    doc = Document()
    doc.add_heading("Literature Review Matrix", level=1)

    table = doc.add_table(rows=1, cols=len(HEADERS))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(HEADERS):
        hdr[i].text = h

    for p in papers_data:
        row = table.add_row().cells
        for i, val in enumerate(_row_values(p)):
            row[i].text = str(val)

    path = os.path.join(EXPORT_DIR, filename)
    doc.save(path)
    return path


def export_to_excel(papers_data: list, filename: str = "literature_review.xlsx") -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Literature Review"
    ws.append(HEADERS)

    for p in papers_data:
        ws.append(_row_values(p))

    path = os.path.join(EXPORT_DIR, filename)
    wb.save(path)
    return path
