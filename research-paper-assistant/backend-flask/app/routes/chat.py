from flask import Blueprint, request, jsonify

from app.database import SessionLocal
from app import crud
from app.core.embeddings import embed_text
from app.core.vector_store import query_relevant_chunks
from app.core.llm_client import call_llm
from app.core.prompts.chat_answer import chat_answer_prompt

bp = Blueprint("chat", __name__, url_prefix="/chat")


@bp.route("/", methods=["POST"])
def ask_question():
    data = request.get_json(silent=True) or {}
    paper_ids = data.get("paper_ids", [])
    question = (data.get("question") or "").strip()

    if not paper_ids:
        return jsonify({"error": "Provide at least 1 paper_id."}), 400
    if not question:
        return jsonify({"error": "Provide a non-empty question."}), 400

    db = SessionLocal()
    try:
        # Look up paper titles up front so retrieved chunks can be attributed
        titles_by_id = {}
        for pid in paper_ids:
            paper = crud.get_paper(db, pid)
            if not paper:
                return jsonify({"error": f"Paper {pid} not found"}), 404
            titles_by_id[pid] = paper.title

        question_embedding = embed_text(question)
        raw_chunks = query_relevant_chunks(paper_ids, question_embedding, top_k=6)

        if not raw_chunks:
            return jsonify({
                "answer": (
                    "No indexed text was found for the selected paper(s) — this can "
                    "happen if the PDF had no extractable text. Try re-uploading it."
                ),
                "sources": [],
            })

        retrieved = [
            {"content": c["content"], "paper_title": titles_by_id.get(c["paper_id"], "Unknown paper")}
            for c in raw_chunks
        ]

        answer = call_llm(chat_answer_prompt(question, retrieved))

        sources = [
            {"paper_id": c["paper_id"], "title": titles_by_id.get(c["paper_id"], "Unknown paper")}
            for c in raw_chunks
        ]
        # de-duplicate sources while preserving order
        seen = set()
        unique_sources = []
        for s in sources:
            if s["paper_id"] not in seen:
                seen.add(s["paper_id"])
                unique_sources.append(s)

        return jsonify({"answer": answer, "sources": unique_sources})
    finally:
        db.close()
