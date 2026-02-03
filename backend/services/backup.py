import shutil
from datetime import datetime
from pathlib import Path

from ..config import APP_DIR, DB_PATH

def backup_db(reason: str = "manual") -> str:
    """
    Copy translation.db -> APP_DIR/backup/translation_YYYYMMDD_HHMMSS_reason.db
    Trả về đường dẫn backup (string). Nếu DB chưa tồn tại thì return "".
    """
    try:
        if not Path(DB_PATH).exists():
            return ""
        bk_dir = Path(APP_DIR) / "backup"
        bk_dir.mkdir(parents=True, exist_ok=True)

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_reason = "".join([c for c in (reason or "manual") if c.isalnum() or c in ("-", "_")])[:30]
        out_path = bk_dir / f"translation_{ts}_{safe_reason}.db"

        shutil.copy2(DB_PATH, out_path)
        return str(out_path)
    except Exception:
        # backup fail không nên làm crash app
        return ""
