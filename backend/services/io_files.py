from ..config import FILES_DIR

def project_file_path(project_id: int):
    return FILES_DIR / f"project_{project_id}.txt"

def load_project_original(project_id: int) -> str:
    fp = project_file_path(project_id)
    if fp.exists():
        return fp.read_text(encoding="utf-8-sig")
    return ""

def save_project_original(project_id: int, content: str):
    fp = project_file_path(project_id)
    fp.write_text(content, encoding="utf-8-sig")
