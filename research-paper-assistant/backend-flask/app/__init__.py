from flask import Flask, jsonify
from flask_cors import CORS

from app.database import engine, Base
from app.routes import upload, papers, compare, gaps, clusters, export, chat


def create_app():
    app = Flask(__name__)
    CORS(app)  # allow the React dev server (different port) to call this API

    # Create relational DB tables on startup (SQLite file auto-created)
    Base.metadata.create_all(bind=engine)

    app.register_blueprint(upload.bp)
    app.register_blueprint(papers.bp)
    app.register_blueprint(compare.bp)
    app.register_blueprint(gaps.bp)
    app.register_blueprint(clusters.bp)
    app.register_blueprint(export.bp)
    app.register_blueprint(chat.bp)

    @app.route("/")
    def root():
        return jsonify({
            "status": "ok",
            "message": "Research Paper Comparison Assistant API (Flask) is running",
        })

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error", "detail": str(e)}), 500

    return app
