from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import crud

router = APIRouter(prefix="/papers", tags=["papers"])


@router.get("/")
def list_papers(db: Session = Depends(get_db)):
    papers = crud.get_all_papers(db)
    return [
        {"paper_id": p.paper_id, "title": p.title, "year": p.year, "file_path": p.file_path}
        for p in papers
    ]


@router.get("/{paper_id}")
def get_paper_detail(paper_id: int, db: Session = Depends(get_db)):
    paper = crud.get_paper(db, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    sections = {s.section_type: s.content for s in paper.sections}
    return {"paper_id": paper.paper_id, "title": paper.title, "sections": sections}
