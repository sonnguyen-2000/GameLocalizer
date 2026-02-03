from flask import Flask, render_template
from flask_cors import CORS
from .db import init_db
from .config import HOST, PORT
from flask import jsonify

from .routes import (
    projects_bp, strings_bp, repeats_bp, glossary_bp,
    maintenance_bp, export_bp, upload_bp
)

from .services.logger import setup_logging
setup_logging()

import sys
from pathlib import Path

def resource_path(rel: str) -> str:
    """
    DEV: base = thư mục root project (GameLocalizer)
    EXE: base = sys._MEIPASS (thư mục PyInstaller giải nén)
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent  # GameLocalizer/
    return str(base / rel)

APP_VERSION = "0.1.0"

def create_app():
    app = Flask(
    __name__,
    template_folder=resource_path("frontend/templates"),
    static_folder=resource_path("frontend/static"),
    static_url_path="/static",
    )
    print("[PATH] templates:", app.template_folder)
    print("[PATH] static:", app.static_folder)
    CORS(app, resources={r"/*": {"origins": "*"}})
    init_db()

    # UI
    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/favicon.ico")
    def favicon():
        return ("", 204)
    
    @app.get("/health")
    def health():
        return jsonify({
        "status": "ok",
        "app": "GameLocalizer",
        "version": APP_VERSION
    })

    # ✅ Giữ URL cũ cho JS khỏi sửa nhiều
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(upload_bp, url_prefix="/upload")
    # strings_bp chứa /data /update_single /get_batch /apply_ai
    app.register_blueprint(strings_bp, url_prefix="")
    app.register_blueprint(repeats_bp, url_prefix="/repeats")
    app.register_blueprint(glossary_bp, url_prefix="/glossary")
    app.register_blueprint(maintenance_bp, url_prefix="")
    app.register_blueprint(export_bp, url_prefix="/export")
    
    return app

def main():
    app = create_app()
    print(f"[OK] Open: http://{HOST}:{PORT}/")
    print(f"[OK] Health: http://{HOST}:{PORT}/health")
    app.run(host=HOST, port=PORT, debug=False, use_reloader=False)

if __name__ == "__main__":
    main()