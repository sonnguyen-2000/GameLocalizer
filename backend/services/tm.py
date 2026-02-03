from .timeutil import now_iso
from ..db.session import db_session
from ..db.models import TMRow

def tm_upsert(project_id: int, src: str, dst: str):
    src = (src or "").strip()
    dst = (dst or "").strip()
    if not src or not dst:
        return
    with db_session() as s:
        hit = s.query(TMRow).filter(TMRow.project_id == int(project_id), TMRow.src == src).first()
        if hit:
            hit.dst = dst
            hit.count = int(hit.count or 1) + 1
            hit.last_used_at = now_iso()
        else:
            s.add(TMRow(
                project_id=int(project_id),
                src=src,
                dst=dst,
                count=1,
                created_at=now_iso(),
                last_used_at=now_iso(),
                pinned=False
            ))

def tm_get_suggestion(project_id: int, src: str):
    src = (src or "").strip()
    if not src:
        return None
    with db_session() as s:
        hit = s.query(TMRow).filter(TMRow.project_id == int(project_id), TMRow.src == src).first()
        if not hit:
            return None
        dst = (hit.dst or "").strip()
        if not dst:
            return None
        return {"dst": dst, "count": int(hit.count or 1), "pinned": bool(hit.pinned)}
