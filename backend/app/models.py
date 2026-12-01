
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class UserDB(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False
    )


class TaskDB(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    course: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    due_date: Mapped[str] = mapped_column(
        String(50), nullable=False
    )
    priority: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Medium"
    )
    difficulty: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Medium"
    )
    estimated_hours: Mapped[float] = mapped_column(
        Float, nullable=False, default=1.0
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )


class StudyPlanDB(Base):
    __tablename__ = "study_plans"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    plan: Mapped[str] = mapped_column(
        Text, nullable=False
    )
    source: Mapped[str] = mapped_column(
        String(20), nullable=False
    )
    available_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False
    )
    availability_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
