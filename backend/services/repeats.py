from collections import Counter
from .timeutil import now_iso
from ..db.session import db_session
from ..db.models import FreqRow

def freq_rebuild(project_id: int, raws: list[str]):
    c = Counter([(r or "").strip() for r in raws if (r or "").strip() != ""])
    with db_session() as s:
        s.query(FreqRow).filter(FreqRow.project_id == int(project_id)).delete()
        for raw, cnt in c.items():
            s.add(FreqRow(
                project_id=int(project_id),
                raw=raw,
                count=int(cnt),
                updated_at=now_iso()
            ))

def freq_top(project_id: int, min_count: int = 2, limit: int = 200, q: str = ""):
    q = (q or "").strip().lower()
    with db_session() as s:
        items = s.query(FreqRow).filter(
            FreqRow.project_id == int(project_id),
            FreqRow.count >= int(min_count)
        ).all()

    if q:
        items = [x for x in items if q in (x.raw or "").lower()]

    items.sort(key=lambda x: (int(x.count or 0), len(x.raw or "")), reverse=True)
    return items[:limit]
