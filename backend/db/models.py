from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from . import Base
from ..services.timeutil import now_iso

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    created_at = Column(String(40), nullable=False, default=now_iso)
    content_hash = Column(String(64), nullable=False)

class StringRow(Base):
    __tablename__ = "strings"
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

    sid = Column(Integer, nullable=False)
    handle = Column(String(255), nullable=False)
    raw = Column(Text, nullable=False)
    translated = Column(Text, nullable=False, default="")
    issues_json = Column(Text, nullable=False, default="[]")
    updated_at = Column(String(40), nullable=True)

    project = relationship("Project")

    __table_args__ = (
        UniqueConstraint("project_id", "sid", name="uq_strings_project_sid"),
        Index("ix_strings_project_raw", "project_id", "raw"),
        Index("ix_strings_project_translated", "project_id", "translated"),
        Index("ix_strings_project_handle", "project_id", "handle"),
    )

class GlossaryRow(Base):
    __tablename__ = "glossary"
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    term_src = Column(String(255), nullable=False)
    term_dst = Column(String(255), nullable=False)
    note = Column(Text, nullable=False, default="")

    __table_args__ = (
        UniqueConstraint("project_id", "term_src", name="uq_glossary_project_src"),
        Index("ix_glossary_project_src", "project_id", "term_src"),
    )

class TMRow(Base):
    __tablename__ = "tm"
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    src = Column(Text, nullable=False)
    dst = Column(Text, nullable=False)
    count = Column(Integer, nullable=False, default=1)
    created_at = Column(String(40), nullable=False, default=now_iso)
    last_used_at = Column(String(40), nullable=False, default=now_iso)
    pinned = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        UniqueConstraint("project_id", "src", name="uq_tm_project_src"),
        Index("ix_tm_project_src", "project_id", "src"),
    )

class FreqRow(Base):
    __tablename__ = "freq"
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    raw = Column(Text, nullable=False)
    count = Column(Integer, nullable=False, default=1)
    updated_at = Column(String(40), nullable=False, default=now_iso)

    __table_args__ = (
        UniqueConstraint("project_id", "raw", name="uq_freq_project_raw"),
        Index("ix_freq_project_count", "project_id", "count"),
    )
