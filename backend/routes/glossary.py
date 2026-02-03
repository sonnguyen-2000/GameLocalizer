from flask import Blueprint, jsonify, request
from ..db.session import db_session
from ..db.models import GlossaryRow
from ..services.projects import get_current_project_or_none, get_current_project_id

bp = Blueprint("glossary", __name__)

def require_project():
    proj = get_current_project_or_none()
    if not proj:
        return None, (jsonify({"status": "error", "msg": "Chưa có project. Hãy nạp file hoặc chọn project."}), 400)
    return proj, None

@bp.get("")
def get_glossary():
    proj = get_current_project_or_none()
    if not proj:
        return jsonify([])

    project_id = get_current_project_id()
    with db_session() as s:
        items = s.query(GlossaryRow).filter(GlossaryRow.project_id == int(project_id)).all()

    out = [{
        "doc_id": x.id,
        "project_id": x.project_id,
        "term_src": x.term_src,
        "term_dst": x.term_dst,
        "note": x.note
    } for x in items]
    out.sort(key=lambda a: (a.get("term_src", "") or "").lower())
    return jsonify(out)

@bp.post("")
def upsert_glossary():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    data = request.json or {}
    term_src = (data.get("term_src") or "").strip()
    term_dst = (data.get("term_dst") or "").strip()
    note = (data.get("note") or "").strip()

    if not term_src or not term_dst:
        return jsonify({"status": "error", "msg": "Thiếu term_src/term_dst"}), 400

    with db_session() as s:
        existing = s.query(GlossaryRow).filter(
            GlossaryRow.project_id == int(project_id),
            GlossaryRow.term_src == term_src
        ).first()

        if existing:
            existing.term_dst = term_dst
            existing.note = note
        else:
            s.add(GlossaryRow(
                project_id=int(project_id),
                term_src=term_src,
                term_dst=term_dst,
                note=note
            ))

    return jsonify({"status": "ok"})

@bp.post("/delete")
def delete_glossary():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    data = request.json or {}
    term_src = (data.get("term_src") or "").strip()
    if not term_src:
        return jsonify({"status": "error", "msg": "Thiếu term_src"}), 400

    with db_session() as s:
        s.query(GlossaryRow).filter(
            GlossaryRow.project_id == int(project_id),
            GlossaryRow.term_src == term_src
        ).delete()

    return jsonify({"status": "ok"})
