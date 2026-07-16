from flask import Blueprint, request, jsonify
from app.database import SessionLocal
from app.core.summarize import get_paper_summary_bundle
from app.core.llm_client import call_llm
from app.core.prompts.comparison import comparison_prompt

bp = Blueprint("compare", __name__, url_prefix="/compare")


@bp.route("/", methods=["POST"])
def compare_papers():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    if not paper_ids or len(paper_ids) < 2:
        return jsonify({"error": "Provide at least 2 paper_ids to compare."}), 400

    db = SessionLocal()
    try:
        papers_data = [get_paper_summary_bundle(db, pid) for pid in paper_ids]
        result = call_llm(comparison_prompt(papers_data))
        return jsonify({"papers": papers_data, "comparison": result})
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    finally:
        db.close()
