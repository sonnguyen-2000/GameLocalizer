import re, json
from flask import Blueprint, jsonify, request
from ..db.session import db_session
from ..db.models import StringRow
from ..services.projects import get_current_project_or_none, get_current_project_id, compute_done_total
from ..services.qa import compute_issues
from ..services.jsonutil import issues_from_json, issues_to_json
from ..services.timeutil import now_iso
from ..services.tm import tm_upsert

bp = Blueprint("strings", __name__)

def require_project():
    proj = get_current_project_or_none()
    if not proj:
        return None, (jsonify({"status": "error", "msg": "Chưa có project. Hãy nạp file hoặc chọn project."}), 400)
    return proj, None

@bp.get("/data")
def get_data():
    proj = get_current_project_or_none()
    if not proj:
        return jsonify({
            "status": "ok", "items": [], "total": 0, "done": 0,
            "filtered_total": 0, "page": 1, "page_size": 100,
            "total_pages": 1, "start_index": 0, "end_index": 0,
        })

    project_id = get_current_project_id()
    filter_mode = request.args.get("filter", "all")
    search_q = (request.args.get("q", "") or "").lower()

    try:
        page = int(request.args.get("page", "1"))
    except Exception:
        page = 1
    try:
        page_size = int(request.args.get("page_size", "100"))
    except Exception:
        page_size = 100

    page = max(1, page)
    page_size = max(10, min(500, page_size))

    with db_session() as s:
        base_q = s.query(StringRow).filter(StringRow.project_id == int(project_id))
        total = base_q.count()
        done = s.query(StringRow).filter(StringRow.project_id == int(project_id), StringRow.translated != "").count()
        all_items = base_q.all()

    filtered = []
    for item in all_items:
        if filter_mode == "none" and (item.translated or "").strip() != "":
            continue
        if filter_mode == "issues":
            if not issues_from_json(item.issues_json):
                continue
        if search_q:
            if not (search_q in (item.handle or "").lower()
                    or search_q in (item.raw or "").lower()
                    or search_q in (item.translated or "").lower()):
                continue
        filtered.append(item)

    filtered_total = len(filtered)
    total_pages = max(1, (filtered_total + page_size - 1) // page_size)
    if page > total_pages:
        page = total_pages

    start = (page - 1) * page_size
    end = start + page_size
    page_items = filtered[start:end]

    out_items = [{
        "project_id": x.project_id,
        "id": x.sid,
        "handle": x.handle,
        "raw": x.raw,
        "translated": x.translated,
        "issues": issues_from_json(x.issues_json),
        "updated_at": x.updated_at,
        "len_raw": len(x.raw or ""),
        "len_tr": len(x.translated or "")
    } for x in page_items]

    return jsonify({
        "status": "ok",
        "items": out_items,
        "total": total,
        "done": done,
        "filtered_total": filtered_total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "start_index": (start + 1) if filtered_total else 0,
        "end_index": min(end, filtered_total) if filtered_total else 0,
    })

@bp.post("/update_single")
def update_single():
    proj, err = require_project()
    if err:
        return err

    project_id = get_current_project_id()
    req = request.json or {}
    sid = int(req.get("id"))
    translated = req.get("translated", "")

    with db_session() as s:
        row = s.query(StringRow).filter(
            StringRow.project_id == int(project_id),
            StringRow.sid == sid
        ).first()
        if not row:
            return jsonify({"status": "error", "msg": "String not found"}), 404

        raw_text = row.raw or ""
        issues = compute_issues(raw_text, translated)
        issues_j = issues_to_json(issues)

        # sync all duplicates by raw
        s.query(StringRow).filter(
            StringRow.project_id == int(project_id),
            StringRow.raw == raw_text
        ).update({
            "translated": translated,
            "issues_json": issues_j,
            "updated_at": now_iso()
        })

    if (translated or "").strip() != "":
        tm_upsert(int(project_id), raw_text, translated)

    done, total = compute_done_total(int(project_id))

    return jsonify({
        "status": "ok",
        "issues": issues,
        "len_raw": len(raw_text),
        "len_tr": len(translated or ""),
        "done": done,
        "total": total
    })

@bp.get("/get_batch")
def get_batch():
    proj, err = require_project()
    if err:
        return err
    project_id = get_current_project_id()
    size = int(request.args.get("size", 20))

    with db_session() as s:
        rows = s.query(StringRow).filter(
            StringRow.project_id == int(project_id),
            StringRow.translated == ""
        ).order_by(StringRow.sid.asc()).limit(size).all()

    return jsonify([{"id": r.sid, "original": r.raw} for r in rows])

@bp.post("/apply_ai")
def apply_ai():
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
                if "id" not in entry:
                    continue
                sid = int(entry["id"])
                val = entry.get("translated")
                if val is None:
                    val = entry.get("original", "")

                row = s.query(StringRow).filter(
                    StringRow.project_id == int(project_id),
                    StringRow.sid == sid
                ).first()
                if not row:
                    continue

                raw_text = row.raw or ""
                issues = compute_issues(raw_text, val)
                issues_j = issues_to_json(issues)

                s.query(StringRow).filter(
                    StringRow.project_id == int(project_id),
                    StringRow.raw == raw_text
                ).update({
                    "translated": val,
                    "issues_json": issues_j,
                    "updated_at": now_iso()
                })

                if (val or "").strip() != "":
                    tm_upsert(int(project_id), raw_text, val)
                count += 1

        return jsonify({"status": "ok", "count": count})
    except Exception:
        return jsonify({"status": "error", "msg": "JSON lỗi hoặc format sai."}), 400
