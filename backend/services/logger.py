import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from ..config import APP_DIR

def setup_logging():
    log_dir = Path(APP_DIR) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "app.log"

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # tránh add handler nhiều lần khi reload
    if any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        return

    handler = RotatingFileHandler(
        log_path, maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    handler.setFormatter(fmt)
    logger.addHandler(handler)
