
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import get_current_user
from .database import get_db
from .models import TaskDB, UserDB

router = APIRouter(prefix="/tasks", tags=["Tasks"])


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    course: str = Field(min_length=1, max_length=255)
    due_date: str
    priority: Literal["Low", "Medium", "High"] = "Medium"
    difficulty: Literal["Easy", "Medium", "Hard"] = "Medium"
    estimated_hours: float = Field(
        default=1.0, gt=0, allow_inf_nan=False
    )

    @field_validator("title", "course")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: str) -> str:
        try:
            parsed_date = date.fromisoformat(value)
        except ValueError:
            raise ValueError(
                "Due date must be a valid date in YYYY-MM-DD format."
            ) from None

        if parsed_date.isoformat() != value:
            raise ValueError(
                "Due date must use YYYY-MM-DD format."
            )

        return value


class Task(TaskCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[UserDB, Depends(get_current_user)]


@router.post("/", response_model=Task, status_code=201)
def create_task(
    task: TaskCreate, db: DbSession, user: CurrentUser
):
    new_task = TaskDB(
        **task.model_dump(),
        user_id=user.id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@router.get("/", response_model=list[Task])
def get_tasks(db: DbSession, user: CurrentUser):
    return db.scalars(
        select(TaskDB)
        .where(TaskDB.user_id == user.id)
        .order_by(TaskDB.id)
    ).all()


@router.put("/{task_id}", response_model=Task)
def update_task(
    task_id: int,
    task: TaskCreate,
    db: DbSession,
    user: CurrentUser,
):
    existing_task = db.scalar(
        select(TaskDB).where(
            TaskDB.id == task_id,
            TaskDB.user_id == user.id,
        )
    )

    if existing_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    for field, value in task.model_dump().items():
        setattr(existing_task, field, value)

    db.commit()
    db.refresh(existing_task)
    return existing_task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: DbSession,
    user: CurrentUser,
):
    existing_task = db.scalar(
        select(TaskDB).where(
            TaskDB.id == task_id,
            TaskDB.user_id == user.id,
        )
    )

    if existing_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    db.delete(existing_task)
    db.commit()

    return Response(status_code=204)
