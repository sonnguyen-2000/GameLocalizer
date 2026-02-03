import re
import hashlib
from .timeutil import now_iso
from .io_files import save_project_original
from .repeats import freq_rebuild
from ..db.session import db_session
from ..db.models import Project, StringRow

PATTERN = r'1 string handle = "([^"]*)"\s*[\r\n]+\s*1 string word = "([^"]*)"'

def parse_upload(content: str):
    matches = list(re.finditer(PATTERN, content))
    return matches

def import_project(file_name: str, content: str):
    matches = parse_upload(content)
    if not matches:
        return None, "Không parse được file (regex không match). Kiểm tra format handle/word."

    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()

    raw_list_for_freq = []
    batch = []

    with db_session() as s:
        proj = Project(name=file_name or "untitled.txt", created_at=now_iso(), content_hash=content_hash)
        s.add(proj)
        s.flush()
        project_id = proj.id

        save_project_original(project_id, content)

        for i, m in enumerate(matches):
            raw_text = m.group(2)
            raw_list_for_freq.append(raw_text)
            batch.append(StringRow(
                project_id=project_id,
                sid=i,
                handle=m.group(1),
                raw=raw_text,
                translated="",
                issues_json="[]",
                updated_at=None
            ))
        if batch:
            s.bulk_save_objects(batch)

    freq_rebuild(project_id, raw_list_for_freq)
    return {"project_id": project_id, "count": len(matches)}, None
