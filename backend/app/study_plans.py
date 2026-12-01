from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import get_current_user
from .database import get_db
from .models import TaskDB, UserDB
from .study_planner import generate_study_plan

router = APIRouter(prefix="/study-plans", tags=["Study Plans"])

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[UserDB, Depends(get_current_user)]


class StudyPlanRequest(BaseModel):
    available_minutes: int = Field(ge=15, le=720)


class StudyPlanResponse(BaseModel):
    plan: str
    source: str


@router.post("/generate", response_model=StudyPlanResponse)
def create_study_plan(
    request: StudyPlanRequest,
    db: DbSession,
    user: CurrentUser,
):
    tasks = db.scalars(
        select(TaskDB)
        .where(TaskDB.user_id == user.id)
        .order_by(TaskDB.due_date)
    ).all()

    if not tasks:
        raise HTTPException(
            status_code=400,
            detail="Add at least one academic task first.",
        )

    task_details = "\n".join(
        f"Task {i}: {task.title}, due {task.due_date}."
        for i, task in enumerate(tasks, start=1)
    )

    prompt = (
        f"{task_details}\n"
        "Rank all tasks by urgency."
    )

    order = generate_study_plan(prompt, len(tasks))

    ordered_tasks = list(tasks)
    source = "fallback"

    if order is not None:
        ordered_tasks = [
            tasks[number - 1] for number in order
        ]
        source = "ai"

    remaining = request.available_minutes
    sessions = []
    index = 0

    while remaining > 0:
        task = ordered_tasks[index % len(ordered_tasks)]
        minutes = min(30, remaining)

        sessions.append(
            f"- {minutes} minutes: {task.title} ({task.course})"
        )

        remaining -= minutes
        index += 1

    return StudyPlanResponse(
        plan="\n".join(sessions),
        source=source,
    )