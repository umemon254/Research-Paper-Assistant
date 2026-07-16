from app import models


def create_paper(db, title, file_path, authors=None, year=None, source_type="upload", source_url=None):
    paper = models.Paper(
        title=title,
        file_path=file_path,
        authors=authors,
        year=year,
        source_type=source_type,
        source_url=source_url,
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper


def set_citation_count(db, paper_id, count):
    paper = get_paper(db, paper_id)
    if paper:
        paper.citation_count = count
        db.commit()


def add_section(db, paper_id, section_type, content):
    section = models.Section(paper_id=paper_id, section_type=section_type, content=content)
    db.add(section)
    db.commit()
    db.refresh(section)
    return section


def add_summary(db, paper_id, summary_type, content):
    summary = models.Summary(paper_id=paper_id, summary_type=summary_type, content=content)
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary


def add_limitation(db, paper_id, statement):
    lim = models.Limitation(paper_id=paper_id, statement=statement)
    db.add(lim)
    db.commit()
    db.refresh(lim)
    return lim


def add_chunk(db, paper_id, chunk_index, content):
    chunk = models.PaperChunk(paper_id=paper_id, chunk_index=chunk_index, content=content)
    db.add(chunk)
    db.commit()
    db.refresh(chunk)
    return chunk


def get_paper(db, paper_id):
    return db.query(models.Paper).filter(models.Paper.paper_id == paper_id).first()


def get_all_papers(db):
    return db.query(models.Paper).order_by(models.Paper.paper_id).all()


def get_sections_by_type(db, paper_id, section_type):
    return (
        db.query(models.Section)
        .filter(models.Section.paper_id == paper_id, models.Section.section_type == section_type)
        .all()
    )


def get_summaries(db, paper_id):
    return db.query(models.Summary).filter(models.Summary.paper_id == paper_id).all()


def get_limitations(db, paper_id):
    return db.query(models.Limitation).filter(models.Limitation.paper_id == paper_id).all()


def get_limitations_for_papers(db, paper_ids):
    return (
        db.query(models.Limitation)
        .filter(models.Limitation.paper_id.in_(paper_ids))
        .all()
    )
