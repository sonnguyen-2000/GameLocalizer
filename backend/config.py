import os
from pathlib import Path

# ưu tiên LOCALAPPDATA như bạn đang dùng
def get_app_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "AITransEditor"
    return Path.home() / "AITransEditor"

APP_DIR = get_app_dir()
APP_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = APP_DIR / "translation.db"
FILES_DIR = APP_DIR / "projects"
FILES_DIR.mkdir(parents=True, exist_ok=True)

# file lưu current project để không phụ thuộc biến global khi đóng/mở app
CURRENT_PROJECT_FILE = APP_DIR / "current_project.txt"

HOST = os.environ.get("APP_HOST", "127.0.0.1")
PORT = int(os.environ.get("APP_PORT", "5000"))
