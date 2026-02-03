from .projects import bp as projects_bp
from .strings import bp as strings_bp
from .repeats import bp as repeats_bp
from .glossary import bp as glossary_bp
from .maintenance import bp as maintenance_bp
from .export import bp as export_bp
from .upload import bp as upload_bp

__all__ = [
    "projects_bp",
    "strings_bp",
    "repeats_bp",
    "glossary_bp",
    "maintenance_bp",
    "export_bp",
    "upload_bp",
]

def init_db():
    from . import models  # noqa
    Base.metadata.create_all(bind=engine)
    # ✅ ép SQLite tạo file DB
    with engine.connect() as conn:
        pass
