from flask import Blueprint, jsonify
from app.database import SessionLocal
from app import crud

bp = Blueprint("papers", __name__, url_prefix="/papers")


@bp.route("/", methods=["GET"])
def list_papers():
    db = SessionLocal()
    try:
        papers = crud.get_all_papers(db)
        return jsonify([
            {
                "paper_id": p.paper_id,
                "title": p.title,
                "authors": p.authors,
                "year": p.year,
                "citation_count": p.citation_count,
                "source_type": p.source_type,
            }
            for p in papers
        ])
    finally:
        db.close()


@bp.route("/<int:paper_id>", methods=["GET"])
def get_paper_detail(paper_id):
    db = SessionLocal()
    try:
        paper = crud.get_paper(db, paper_id)
        if not paper:
            return jsonify({"error": "Paper not found"}), 404
        sections = {s.section_type: s.content for s in paper.sections}
        limitations = [l.statement for l in paper.limitations]
        return jsonify({
            "paper_id": paper.paper_id,
            "title": paper.title,
            "authors": paper.authors,
            "year": paper.year,
            "citation_count": paper.citation_count,
            "source_type": paper.source_type,
            "source_url": paper.source_url,
            "sections": sections,
            "limitations": limitations,
        })
    finally:
        db.close()
