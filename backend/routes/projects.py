from flask import Blueprint, jsonify, request
from ..db.session import db_session
from ..db.models import Project
from ..services.projects import get_current_project_or_none, get_current_project_id, set_current_project_id

bp = Blueprint("projects", __name__)

@bp.get("")
def list_projects():
    with db_session() as s:
        items = s.query(Project).order_by(Project.created_at.desc(), Project.id.desc()).all()
    out = [{
        "doc_id": p.id,
        "name": p.name,
        "created_at": p.created_at,
        "content_hash": p.content_hash
    } for p in items]
    return jsonify(out)

@bp.get("/current")
def current_project():
    proj = get_current_project_or_none()
    pid = get_current_project_id()
    if not proj:
        return jsonify({"project_id": None, "project": None})

    proj_out = {
        "doc_id": proj["id"],
        "name": proj["name"],
        "created_at": proj["created_at"],
        "content_hash": proj["content_hash"]
    }
    return jsonify({"project_id": int(pid), "project": proj_out})

@bp.post("/select")
def select_project():
    pid = int((request.json or {}).get("project_id"))
    with db_session() as s:
        proj = s.query(Project).filter(Project.id == pid).first()
        if not proj:
            return jsonify({"status": "error", "msg": "Project not found"}), 404
    set_current_project_id(pid)
    return jsonify({"status": "ok", "project_id": pid})
