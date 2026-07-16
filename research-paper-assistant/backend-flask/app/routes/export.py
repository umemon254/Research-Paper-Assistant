from flask import Blueprint, request, jsonify, send_file
from app.database import SessionLocal
from app.core.summarize import get_paper_summary_bundle
from app.utils.export_utils import export_to_word, export_to_excel

bp = Blueprint("export", __name__, url_prefix="/export")


@bp.route("/word", methods=["POST"])
def export_word():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    if not paper_ids:
        return jsonify({"error": "Provide at least 1 paper_id."}), 400

    db = SessionLocal()
    try:
        papers_data = [get_paper_summary_bundle(db, pid) for pid in paper_ids]
        path = export_to_word(papers_data)
        return send_file(path, as_attachment=True, download_name="literature_review.docx")
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    finally:
        db.close()


@bp.route("/excel", methods=["POST"])
def export_excel():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    if not paper_ids:
        return jsonify({"error": "Provide at least 1 paper_id."}), 400

    db = SessionLocal()
    try:
        papers_data = [get_paper_summary_bundle(db, pid) for pid in paper_ids]
        path = export_to_excel(papers_data)
        return send_file(path, as_attachment=True, download_name="literature_review.xlsx")
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    finally:
        db.close()
