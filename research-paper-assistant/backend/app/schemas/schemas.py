from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PaperOut(BaseModel):
    paper_id: int
    title: str
    year: Optional[int] = None
    file_path: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


class SectionOut(BaseModel):
    section_id: int
    paper_id: int
    section_type: str
    content: str

    class Config:
        from_attributes = True


class SummaryOut(BaseModel):
    summary_id: int
    paper_id: int
    summary_type: str
    content: str

    class Config:
        from_attributes = True


class CompareRequest(BaseModel):
    paper_ids: List[int]


class GapRequest(BaseModel):
    paper_ids: List[int]
