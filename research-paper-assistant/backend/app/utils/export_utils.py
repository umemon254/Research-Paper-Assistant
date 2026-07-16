import os
from docx import Document
from openpyxl import Workbook
from app.config import EXPORT_DIR

os.makedirs(EXPORT_DIR, exist_ok=True)


def export_to_word(papers_data: list, filename: str = "literature_review.docx") -> str:
    doc = Document()
    doc.add_heading("Literature Review Matrix", level=1)

    table = doc.add_table(rows=1, cols=5)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    headers = ["Title", "Objective", "Methodology", "Findings", "Limitations"]
    for i, h in enumerate(headers):
        hdr[i].text = h

    for p in papers_data:
        row = table.add_row().cells
        row[0].text = str(p.get("title", ""))
        row[1].text = str(p.get("objective", ""))
        row[2].text = str(p.get("methodology_summary", ""))
        row[3].text = str(p.get("findings", ""))
        row[4].text = str(p.get("limitation_summary", ""))

    path = os.path.join(EXPORT_DIR, filename)
    doc.save(path)
    return path


def export_to_excel(papers_data: list, filename: str = "literature_review.xlsx") -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Literature Review"

    headers = ["Title", "Objective", "Methodology", "Findings", "Limitations"]
    ws.append(headers)

    for p in papers_data:
        ws.append(
            [
                p.get("title", ""),
                p.get("objective", ""),
                p.get("methodology_summary", ""),
                p.get("findings", ""),
                p.get("limitation_summary", ""),
            ]
        )

    path = os.path.join(EXPORT_DIR, filename)
    wb.save(path)
    return path
