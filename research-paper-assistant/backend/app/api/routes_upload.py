from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import crud
from app.utils.file_storage import save_uploaded_file
from app.core.pdf_parser import extract_text_from_pdf, extract_title
from app.core.section_extractor import extract_sections

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/")
async def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = save_uploaded_file(file)

    raw_text = extract_text_from_pdf(file_path)
    title = extract_title(file_path)
    sections = extract_sections(raw_text)

    paper = crud.create_paper(db, title=title, file_path=file_path)

    for section_type, content in sections.items():
        crud.add_section(db, paper.paper_id, section_type, content)

    return {
        "paper_id": paper.paper_id,
        "title": paper.title,
        "sections_found": list(sections.keys()),
    }
