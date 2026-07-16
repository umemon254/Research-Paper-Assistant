from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import crud
from app.schemas.schemas import CompareRequest
from app.core.llm_client import call_llm
from app.core.prompts.methodology_extract import methodology_extraction_prompt
from app.core.prompts.limitation_extract import limitation_extraction_prompt
from app.core.prompts.comparison import comparison_prompt

router = APIRouter(prefix="/compare", tags=["compare"])


def _get_paper_summaries(db: Session, paper_id: int) -> dict:
    """Generates (or reuses) methodology + limitation summaries for one paper."""
    paper = crud.get_paper(db, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail=f"Paper {paper_id} not found")

    existing = {s.summary_type: s.content for s in crud.get_summaries(db, paper_id)}

    if "methodology_summary" not in existing:
        method_sections = crud.get_sections_by_type(db, paper_id, "methodology")
        text = method_sections[0].content if method_sections else "No methodology section found."
        summary = call_llm(methodology_extraction_prompt(text))
        crud.add_summary(db, paper_id, "methodology_summary", summary)
        existing["methodology_summary"] = summary

    if "limitation_summary" not in existing:
        limit_sections = crud.get_sections_by_type(db, paper_id, "limitations")
        text = limit_sections[0].content if limit_sections else "No limitations section found."
        summary = call_llm(limitation_extraction_prompt(text))
        crud.add_summary(db, paper_id, "limitation_summary", summary)
        existing["limitation_summary"] = summary

    return {
        "title": paper.title,
        "methodology_summary": existing["methodology_summary"],
        "limitation_summary": existing["limitation_summary"],
    }


@router.post("/")
def compare_papers(request: CompareRequest, db: Session = Depends(get_db)):
    papers_data = [_get_paper_summaries(db, pid) for pid in request.paper_ids]
    result = call_llm(comparison_prompt(papers_data))
    return {"papers": papers_data, "comparison": result}
