
import math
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

PRIORITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}
DIFFICULTY_WEIGHT = {"Hard": 3, "Medium": 2, "Easy": 1}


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
        .order_by(TaskDB.due_date, TaskDB.id)
    ).all()

    if not tasks:
        raise HTTPException(
            status_code=400,
            detail="Add at least one academic task first.",
        )

    task_details = "\n".join(
        f"Task {i}: {task.title}, "
        f"course {task.course}, "
        f"due {task.due_date}, "
        f"priority {task.priority}, "
        f"difficulty {task.difficulty}, "
        f"estimated hours {task.estimated_hours}."
        for i, task in enumerate(tasks, start=1)
    )

    prompt = (
        f"{task_details}\n"
        f"Available study time: {request.available_minutes} minutes.\n"
        "Rank all tasks by urgency, considering deadlines, "
        "priority, difficulty, and estimated study hours. "
        "Prefer earlier deadlines and high-priority tasks. "
        "Return only an array of task numbers, "
        "including every task exactly once."
    )

    order = generate_study_plan(prompt, len(tasks))

    ordered_tasks = sorted(
        tasks,
        key=lambda task: (
            task.due_date,
            -PRIORITY_WEIGHT.get(task.priority, 2),
            -DIFFICULTY_WEIGHT.get(task.difficulty, 2),
            -task.estimated_hours,
            task.id,
        ),
    )

    source = "fallback"

    if order is not None:
        ordered_tasks = [
            tasks[number - 1] for number in order
        ]
        source = "ai"

    remaining = request.available_minutes
    sessions = []

    workload = {
        task.id: (
            max(1, math.ceil(task.estimated_hours * 60))
            if math.isfinite(task.estimated_hours)
            else remaining
        )
        for task in ordered_tasks
    }

    while remaining > 0:
        scheduled = False

        for task in ordered_tasks:
            if remaining <= 0:
                break

            if workload[task.id] <= 0:
                continue

            minutes = min(
                30,
                remaining,
                workload[task.id],
            )

            sessions.append(
                f"- {minutes} minutes: "
                f"{task.title} ({task.course})"
            )

            workload[task.id] -= minutes
            remaining -= minutes
            scheduled = True

        if not scheduled:
            break

    if remaining > 0:
        sessions.append(
            f"\nUnused study time: {remaining} minutes."
        )

    return StudyPlanResponse(
        plan="\n".join(sessions),
        source=source,
    )
