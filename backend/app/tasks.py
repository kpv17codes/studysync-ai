from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import get_current_user
from .database import get_db
from .models import TaskDB, UserDB

router = APIRouter(prefix="/tasks", tags=["Tasks"])


class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    course: str = Field(min_length=1)
    due_date: str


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