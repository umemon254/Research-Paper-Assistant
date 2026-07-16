from sqlalchemy.orm import Session
from app.db import models


def create_paper(db: Session, title: str, file_path: str, year: int = None):
    paper = models.Paper(title=title, file_path=file_path, year=year)
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper


def add_section(db: Session, paper_id: int, section_type: str, content: str):
    section = models.Section(paper_id=paper_id, section_type=section_type, content=content)
    db.add(section)
    db.commit()
    db.refresh(section)
    return section


def add_summary(db: Session, paper_id: int, summary_type: str, content: str):
    summary = models.Summary(paper_id=paper_id, summary_type=summary_type, content=content)
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary


def get_paper(db: Session, paper_id: int):
    return db.query(models.Paper).filter(models.Paper.paper_id == paper_id).first()


def get_all_papers(db: Session):
    return db.query(models.Paper).all()


def get_sections_by_type(db: Session, paper_id: int, section_type: str):
    return (
        db.query(models.Section)
        .filter(models.Section.paper_id == paper_id, models.Section.section_type == section_type)
        .all()
    )


def get_summaries(db: Session, paper_id: int):
    return db.query(models.Summary).filter(models.Summary.paper_id == paper_id).all()
