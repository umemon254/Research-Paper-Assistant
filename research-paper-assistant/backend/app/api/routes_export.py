from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.schemas import CompareRequest
from app.utils.export_utils import export_to_word, export_to_excel
from app.api.routes_compare import _get_paper_summaries

router = APIRouter(prefix="/export", tags=["export"])


@router.post("/word")
def export_word(request: CompareRequest, db: Session = Depends(get_db)):
    papers_data = [_get_paper_summaries(db, pid) for pid in request.paper_ids]
    path = export_to_word(papers_data)
    return FileResponse(
        path, filename="literature_review.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@router.post("/excel")
def export_excel(request: CompareRequest, db: Session = Depends(get_db)):
    papers_data = [_get_paper_summaries(db, pid) for pid in request.paper_ids]
    path = export_to_excel(papers_data)
    return FileResponse(
        path, filename="literature_review.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
