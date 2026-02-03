from flask import Blueprint, jsonify
from ..db.session import db_session
from ..db.models import StringRow
from ..db import Base, engine
from ..services.projects import get_current_project_or_none, get_current_project_id, set_current_project_id
from ..services.qa import compute_issues
from ..services.jsonutil import issues_to_json
from ..services.timeutil import now_iso
from ..config import FILES_DIR
from ..services.backup import backup_db

bp = Blueprint("maintenance", __name__)

def require_project():
    proj = get_current_project_or_none()
    if not proj:
        return None, (jsonify({"status": "error", "msg": "Chưa có project. Hãy nạp file hoặc chọn project."}), 400)
    return proj, None

@bp.post("/re_qa_project")
def re_qa_project():
    proj, err = require_project()
    if err:
        return err
    project_id = get_current_project_id()

    with db_session() as s:
        items = s.query(StringRow).filter(StringRow.project_id == int(project_id)).all()
        updated = 0
        for it in items:
            raw = it.raw or ""
            tr = it.translated or ""
            issues = compute_issues(raw, tr) if tr.strip() != "" else []
            it.issues_json = issues_to_json(issues)
            it.updated_at = now_iso()
            updated += 1

    return jsonify({"status": "ok", "updated": updated})

@bp.post("/reset_project")
def reset_project():
    backup_db("reset_project")
    proj, err = require_project()
    if err:
        return err
    project_id = get_current_project_id()

    with db_session() as s:
        s.query(StringRow).filter(StringRow.project_id == int(project_id)).update({
            "translated": "",
            "issues_json": "[]",
            "updated_at": None
        })

    return jsonify({"status": "ok"})

@bp.post("/reset_all")
def reset_all():
    backup_db("reset_all")
    # xóa file project_*.txt
    for fp in FILES_DIR.glob("project_*.txt"):
        try:
            fp.unlink()
        except Exception:
            pass

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    set_current_project_id(None)
    return jsonify({"status": "ok"})

from flask import jsonify
from ..services.backup import backup_db

@bp.post("/backup")
def manual_backup():
    p = backup_db("manual")
    return jsonify({"status": "ok", "path": p})
