from sqlalchemy import Float, ForeignKey, Integer, String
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
    