import re
from pathlib import Path
from ..db.session import db_session
from ..db.models import StringRow
from .io_files import load_project_original

def build_export_text(project_id: int):
    original_content = load_project_original(project_id)
    if not original_content:
        return None, "Không tìm thấy nội dung file gốc của project!"

    with db_session() as s:
        rows = s.query(StringRow).filter(
            StringRow.project_id == int(project_id),
            StringRow.translated != ""
        ).all()

    translated_map = {r.handle: r.translated for r in rows if (r.translated or "").strip() != ""}

    def replacer(match):
        h = match.group(1)
        if h in translated_map:
            prefix = match.group(0).split('"')[0]
            return f'1 string handle = "{h}"\n{prefix}1 string word = "{translated_map[h]}"'
        return match.group(0)

    final_txt = re.sub(
        r'1 string handle = "(.*?)"\s+1 string word = "(.*?)"',
        replacer,
        original_content
    )
    return final_txt, None

def export_to_downloads(file_name: str, final_txt: str):
    export_name = f"{file_name or 'CHS'}_Vietnamese_PRO.txt"
    export_path = Path.home() / "Downloads" / export_name
    export_path.write_text(final_txt, encoding="utf-8-sig")
    return str(export_path)
