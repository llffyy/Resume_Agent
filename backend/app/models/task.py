from datetime import datetime

from sqlalchemy import DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default="created", index=True)
    resume_path: Mapped[str] = mapped_column(Text)
    jd_image_paths: Mapped[list[str]] = mapped_column(JSON, default=list)
    job_title: Mapped[str] = mapped_column(String(255), default="")
    company_name: Mapped[str] = mapped_column(String(255), default="")
    direction: Mapped[str] = mapped_column(String(255), default="")
    jd_text_override: Mapped[str] = mapped_column(Text, default="")
    allow_new_projects: Mapped[int] = mapped_column(Integer, default=1)
    target_style: Mapped[str] = mapped_column(String(64), default="AI 应用工程师")
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    error_message: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
