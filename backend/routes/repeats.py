import re, json
from flask import Blueprint, jsonify, request
from ..db.session import db_session
from ..db.models import StringRow
from ..services.projects import get_current_project_or_none, get_current_project_id
from ..services.repeats import freq_top
from ..services.qa import compute_issues
from ..services.jsonutil import issues_to_json
from ..services.timeutil import now_iso
from ..services.tm import tm_get_suggestion, tm_upsert

bp = Blueprint("repeats", __name__)

def require_project():
    proj = get_current_project_or_none()
    if not proj:
        return None, (jsonify({"status": "error", "msg": "Chưa có project. Hãy nạp file hoặc chọn project."}), 400)
    return proj, None

@bp.get("")
def repeats_list():
    proj = get_current_project_or_none()
    if not proj:
        return jsonify({"status": "error", "msg": "Chưa có project."}), 400

    project_id = get_current_project_id()
    min_c = int(request.args.get("min", "2"))
    limit = int(request.args.get("limit", "120"))
    q = request.args.get("q", "") or ""

    items = freq_top(int(project_id), min_count=min_c, limit=limit, q=q)

    out = []
    with db_session() as s:
        for i, it in enumerate(items):
            raw = it.raw or ""
            any_row = s.query(StringRow).filter(
                StringRow.project_id == int(project_id),
                StringRow.raw == raw,
                StringRow.translated != ""
            ).first()

            cur_tr = ""
            if any_row and (any_row.translated or "").strip():
                cur_tr = any_row.translated
            else:
                sug = tm_get_suggestion(int(project_id), raw)
                if sug:
                    cur_tr = sug.get("dst", "")

            out.append({
                "key": f"{i}",
                "raw": raw,
                "count": int(it.count or 0),
                "current_translation": cur_tr
            })

    return jsonify({"status": "ok", "items": out})

@bp.post("/apply_one")
def repeats_apply_one():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    data = request.json or {}
    raw = (data.get("raw") or "").strip()
    tr = (data.get("translated") or "").strip()
    if not raw or not tr:
        return jsonify({"status": "error", "msg": "Thiếu raw/translated"}), 400

    issues = compute_issues(raw, tr)
    issues_j = issues_to_json(issues)

    with db_session() as s:
        s.query(StringRow).filter(
            StringRow.project_id == int(project_id),
            StringRow.raw == raw
        ).update({
            "translated": tr,
            "issues_json": issues_j,
            "updated_at": now_iso()
        })

    tm_upsert(int(project_id), raw, tr)
    return jsonify({"status": "ok"})

@bp.get("/batch")
def repeats_batch():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    min_c = int(request.args.get("min", "2"))
    limit = int(request.args.get("limit", "80"))

    items = freq_top(int(project_id), min_count=min_c, limit=limit, q="")

    out = []
    with db_session() as s:
        for it in items:
            raw = (it.raw or "").strip()
            any_tr = s.query(StringRow).filter(
                StringRow.project_id == int(project_id),
                StringRow.raw == raw,
                StringRow.translated != ""
            ).first()
            if any_tr and (any_tr.translated or "").strip():
                continue
            out.append({"raw": raw, "count": int(it.count or 0)})

    return jsonify({"status": "ok", "items": out[:limit]})

@bp.post("/apply_ai")
def repeats_apply_ai():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    raw_input = (request.json or {}).get("json_data", "")

    try:
        match = re.search(r"\[\s*\{.*\}\s*\]", raw_input, re.DOTALL)
        if not match:
            return jsonify({"status": "error", "msg": "Không tìm thấy mảng JSON."}), 400

        data = json.loads(match.group(0))
        count = 0

        with db_session() as s:
            for entry in data:
                raw = (entry.get("original") or entry.get("raw") or "").strip()
                tr = (entry.get("translated") or "").strip()
                if not raw or not tr:
                    continue

                issues = compute_issues(raw, tr)
                issues_j = issues_to_json(issues)

                s.query(StringRow).filter(
                    StringRow.project_id == int(project_id),
                    StringRow.raw == raw
                ).update({
                    "translated": tr,
                    "issues_json": issues_j,
                    "updated_at": now_iso()
                })

                tm_upsert(int(project_id), raw, tr)
                count += 1

        return jsonify({"status": "ok", "count": count})
    except Exception:
        return jsonify({"status": "error", "msg": "JSON lỗi hoặc format sai."}), 400
