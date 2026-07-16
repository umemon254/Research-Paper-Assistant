from flask import Blueprint, request, jsonify
from app.database import SessionLocal
from app.core.summarize import get_paper_summary_bundle
from app.core.llm_client import call_llm
from app.core.prompts.gap_finder import gap_finder_prompt
from app.core.clustering import cluster_limitations

bp = Blueprint("gaps", __name__, url_prefix="/gaps")


@bp.route("/", methods=["POST"])
def find_research_gaps():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    if not paper_ids:
        return jsonify({"error": "Provide at least 1 paper_id."}), 400

    db = SessionLocal()
    try:
        papers_data = [get_paper_summary_bundle(db, pid) for pid in paper_ids]
        common_limitations = cluster_limitations(paper_ids)
        result = call_llm(gap_finder_prompt(papers_data, common_limitations))
        return jsonify({
            "papers": papers_data,
            "common_limitations": common_limitations[:5],
            "research_gaps": result,
        })
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    finally:
        db.close()
