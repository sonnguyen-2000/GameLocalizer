from flask import Blueprint, jsonify, request

from ..services.upload import import_project
from ..services.projects import set_current_project_id
from ..services.backup import backup_db

bp = Blueprint("upload", __name__)

@bp.post("")
def upload_file():
    # backup trạng thái cũ (nếu có)
    backup_db("before_upload")

    file = request.files.get("file")
    if not file:
        return jsonify({"status": "error", "msg": "No file"}), 400

    raw_bytes = file.read()
    try:
        content = raw_bytes.decode("utf-8-sig")
    except Exception:
        content = raw_bytes.decode("utf-8", errors="replace")

    info, err = import_project(file.filename or "untitled.txt", content)
    if err:
        return jsonify({"status": "error", "msg": err}), 400

    set_current_project_id(info["project_id"])

    # backup snapshot sau upload thành công
    backup_db("after_upload")

    return jsonify({
        "status": "success",
        "count": info["count"],
        "project_id": info["project_id"]
    })
