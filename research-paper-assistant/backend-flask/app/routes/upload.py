from flask import Blueprint, request, jsonify

from app.database import SessionLocal
from app.utils.file_storage import save_uploaded_file
from app.core.link_fetcher import fetch_pdf_from_url, LinkFetchError
from app.core.ingestion import ingest_pdf

bp = Blueprint("upload", __name__, url_prefix="/upload")


@bp.route("/", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file provided. Send a multipart form with key 'file'."}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Empty filename."}), 400
    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400

    db = SessionLocal()
    try:
        file_path = save_uploaded_file(file)
        result = ingest_pdf(db, file_path, source_type="upload")
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to process PDF: {e}"}), 500
    finally:
        db.close()


@bp.route("/link", methods=["POST"])
def upload_link():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "No URL provided. Send JSON like {'url': 'https://...'}"}), 400

    db = SessionLocal()
    try:
        file_path = fetch_pdf_from_url(url)
        result = ingest_pdf(db, file_path, source_type="link", source_url=url)
        return jsonify(result), 200
    except LinkFetchError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to process PDF from link: {e}"}), 500
    finally:
        db.close()
