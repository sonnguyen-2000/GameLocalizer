from flask import Blueprint, jsonify, send_file
from ..services.projects import get_current_project_or_none, get_current_project_id
from ..services.export import build_export_text, export_to_downloads

bp = Blueprint("export", __name__)

def require_project():
    proj = get_current_project_or_none()
    if not proj:
        return None, (jsonify({"status": "error", "msg": "Chưa có project. Hãy nạp file hoặc chọn project."}), 400)
    return proj, None

@bp.get("")
def export():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    final_txt, e = build_export_text(int(project_id))
    if e:
        return e, 400

    export_path = export_to_downloads(proj["name"], final_txt)
    return send_file(export_path, as_attachment=True)
