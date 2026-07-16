from flask import Blueprint, request, jsonify
from app.core.clustering import cluster_limitations

bp = Blueprint("clusters", __name__, url_prefix="/clusters")


@bp.route("/", methods=["POST"])
def get_limitation_clusters():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    if not paper_ids:
        return jsonify({"error": "Provide at least 1 paper_id."}), 400

    try:
        clusters = cluster_limitations(paper_ids)
        return jsonify({"clusters": clusters})
    except Exception as e:
        return jsonify({"error": f"Clustering failed: {e}"}), 500
