from datetime import datetime
from sqlalchemy import String, Text, Integer, DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


class KnownError(Base):
    __tablename__ = "known_errors"

    id: Mapped[int]           = mapped_column(Integer, primary_key=True, index=True)
    error_code: Mapped[str]   = mapped_column(String(30), unique=True, nullable=False)
    title: Mapped[str]        = mapped_column(String(200), nullable=False)
    symptoms: Mapped[str]     = mapped_column(Text, nullable=False)
    root_cause: Mapped[str]   = mapped_column(Text, nullable=False)
    workaround: Mapped[str]   = mapped_column(Text, nullable=False)
    permanent_fix: Mapped[str]= mapped_column(Text, nullable=False)
    category: Mapped[str]     = mapped_column(String(50), default="General")
    severity: Mapped[str]     = mapped_column(String(20), default="Medium")
    tags: Mapped[str]         = mapped_column(Text, default="")   # comma-separated
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[int]               = mapped_column(Integer, primary_key=True, index=True)
    incident_id: Mapped[str]      = mapped_column(String(50), unique=True, nullable=False)
    title: Mapped[str]            = mapped_column(String(200), nullable=False)
    description: Mapped[str]      = mapped_column(Text, nullable=False)
    symptoms: Mapped[str]         = mapped_column(Text, nullable=False)
    category: Mapped[str]         = mapped_column(String(50), default="General")
    resolution: Mapped[str]       = mapped_column(Text, nullable=False)
    root_cause: Mapped[str]       = mapped_column(Text, nullable=False)
    resolution_time_mins: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolved_by: Mapped[str | None]= mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime]  = mapped_column(DateTime, default=datetime.utcnow)


class SearchLog(Base):
    __tablename__ = "search_logs"

    id: Mapped[int]              = mapped_column(Integer, primary_key=True, index=True)
    query: Mapped[str]           = mapped_column(Text, nullable=False)
    top_match_type: Mapped[str]  = mapped_column(String(20))   # kedb | incident | none
    top_match_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    confidence: Mapped[float]    = mapped_column(Float, default=0.0)
    searched_at: Mapped[datetime]= mapped_column(DateTime, default=datetime.utcnow)
