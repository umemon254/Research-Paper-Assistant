from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.schemas import GapRequest
from app.core.llm_client import call_llm
from app.core.prompts.gap_finder import gap_finder_prompt
from app.api.routes_compare import _get_paper_summaries

router = APIRouter(prefix="/gaps", tags=["gaps"])


@router.post("/")
def find_research_gaps(request: GapRequest, db: Session = Depends(get_db)):
    papers_data = [_get_paper_summaries(db, pid) for pid in request.paper_ids]
    result = call_llm(gap_finder_prompt(papers_data))
    return {"papers": papers_data, "research_gaps": result}
