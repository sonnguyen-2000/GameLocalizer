from ..config import CURRENT_PROJECT_FILE
from ..db.session import db_session
from ..db.models import Project

def get_current_project_id() -> int | None:
    if not CURRENT_PROJECT_FILE.exists():
        return None
    try:
        v = CURRENT_PROJECT_FILE.read_text(encoding="utf-8").strip()
        return int(v) if v else None
    except Exception:
        return None

def set_current_project_id(project_id: int | None):
    CURRENT_PROJECT_FILE.parent.mkdir(parents=True, exist_ok=True)
    CURRENT_PROJECT_FILE.write_text("" if project_id is None else str(int(project_id)), encoding="utf-8")

def get_current_project_or_none():
    pid = get_current_project_id()
    with db_session() as s:
        if pid is None:
            newest = s.query(Project).order_by(Project.id.desc()).first()
            if newest:
                pid = newest.id
                set_current_project_id(pid)

        if pid is None:
            return None

        proj = s.query(Project).filter(Project.id == int(pid)).first()
        if not proj:
            set_current_project_id(None)
            return None

        return {
            "id": proj.id,
            "name": proj.name,
            "created_at": proj.created_at,
            "content_hash": proj.content_hash
        }

def compute_done_total(project_id: int):
    from ..db.models import StringRow
    with db_session() as s:
        total = s.query(StringRow).filter(StringRow.project_id == int(project_id)).count()
        done = s.query(StringRow).filter(StringRow.project_id == int(project_id), StringRow.translated != "").count()
        return done, total
