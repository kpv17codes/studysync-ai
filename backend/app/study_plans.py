
import json
import math
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import get_current_user
from .availability import AvailabilityPeriod, validate_availability
from .database import get_db
from .models import StudyPlanDB, TaskDB, UserDB
from .study_planner import generate_study_plan

router = APIRouter(prefix="/study-plans", tags=["Study Plans"])

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[UserDB, Depends(get_current_user)]

PRIORITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}
DIFFICULTY_WEIGHT = {"Hard": 3, "Medium": 2, "Easy": 1}


class StudyPlanRequest(BaseModel):
    available_minutes: int | None = Field(
        default=None, ge=15, le=720
    )

    availability_periods: list[AvailabilityPeriod] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_study_time(self):
        if self.availability_periods:
            if self.available_minutes is not None:
                raise ValueError(
                    "Provide availability periods or available "
                    "minutes, not both."
                )

            self.availability_periods = validate_availability(
                self.availability_periods
            )

            total = sum(
                period.duration_minutes
                for period in self.availability_periods
            )

            if not 15 <= total <= 720:
                raise ValueError(
                    "Total study time must be between "
                    "15 and 720 minutes."
                )

        elif self.available_minutes is None:
            raise ValueError(
                "Provide at least one availability period "
                "or available minutes."
            )

        return self

    @property
    def total_minutes(self) -> int:
        if self.availability_periods:
            return sum(
                period.duration_minutes
                for period in self.availability_periods
            )

        return self.available_minutes or 0


class StudyPlanResponse(BaseModel):
    id: int
    plan: str
    source: str
    available_minutes: int
    availability_periods: list[AvailabilityPeriod]
    created_at: datetime


def format_time(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def serialize_plan(plan: StudyPlanDB) -> StudyPlanResponse:
    return StudyPlanResponse(
        id=plan.id,
        plan=plan.plan,
        source=plan.source,
        available_minutes=plan.available_minutes,
        availability_periods=[
            AvailabilityPeriod.model_validate(period)
            for period in json.loads(plan.availability_json)
        ],
        created_at=plan.created_at,
    )


@router.get("/", response_model=list[StudyPlanResponse])
def get_saved_plans(
    db: DbSession,
    user: CurrentUser,
):
    plans = db.scalars(
        select(StudyPlanDB)
        .where(StudyPlanDB.user_id == user.id)
        .order_by(
            StudyPlanDB.created_at.desc(),
            StudyPlanDB.id.desc(),
        )
    ).all()

    return [serialize_plan(plan) for plan in plans]


@router.get("/{plan_id}", response_model=StudyPlanResponse)
def get_saved_plan(
    plan_id: int,
    db: DbSession,
    user: CurrentUser,
):
    plan = db.scalar(
        select(StudyPlanDB).where(
            StudyPlanDB.id == plan_id,
            StudyPlanDB.user_id == user.id,
        )
    )

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found.",
        )

    return serialize_plan(plan)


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

    availability_details = "\n".join(
        f"{period.date}: "
        f"{period.start_time.strftime('%H:%M')} to "
        f"{period.end_time.strftime('%H:%M')}"
        for period in request.availability_periods
    )

    prompt = (
        f"{task_details}\n"
        f"Available study time: {request.total_minutes} minutes.\n"
        f"{availability_details}\n"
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

    remaining = request.total_minutes
    sessions: list[str] = []

    workload = {
        task.id: (
            max(
                1,
                math.ceil(
                    min(
                        task.estimated_hours,
                        request.total_minutes / 60,
                    ) * 60
                ),
            )
            if math.isfinite(task.estimated_hours)
            else remaining
        )
        for task in ordered_tasks
    }

    if request.availability_periods:
        periods = [
            (
                period.date.isoformat(),
                period.start_time.hour * 60
                + period.start_time.minute,
                period.duration_minutes,
            )
            for period in request.availability_periods
        ]
    else:
        periods = [
            ("", 0, request.total_minutes)
        ]

    task_index = 0

    for period_date, start, duration in periods:
        period_remaining = duration
        current_time = start
        heading_added = False

        while period_remaining > 0:
            if not any(
                workload[task.id] > 0
                and (
                    not period_date
                    or period_date <= task.due_date
                )
                for task in ordered_tasks
            ):
                break

            task = ordered_tasks[
                task_index % len(ordered_tasks)
            ]
            task_index += 1

            if workload[task.id] <= 0:
                continue

            if period_date and period_date > task.due_date:
                continue

            minutes = min(
                30,
                period_remaining,
                workload[task.id],
            )

            if period_date:
                if not heading_added:
                    if sessions:
                        sessions.append("")

                    sessions.append(
                        f"{period_date} | "
                        f"{format_time(start)} - "
                        f"{format_time(start + duration)}"
                    )
                    heading_added = True

                sessions.append(
                    f"- {format_time(current_time)} - "
                    f"{format_time(current_time + minutes)}: "
                    f"{task.title} ({task.course}) "
                    f"[{minutes} minutes]"
                )
            else:
                sessions.append(
                    f"- {minutes} minutes: "
                    f"{task.title} ({task.course})"
                )

            workload[task.id] -= minutes
            period_remaining -= minutes
            remaining -= minutes
            current_time += minutes

    if remaining > 0:
        sessions.append(
            f"\nUnused study time: {remaining} minutes."
        )

    saved_plan = StudyPlanDB(
        user_id=user.id,
        plan="\n".join(sessions),
        source=source,
        available_minutes=request.total_minutes,
        availability_json=json.dumps(
            [
                period.model_dump(mode="json")
                for period in request.availability_periods
            ]
        ),
    )

    db.add(saved_plan)
    db.commit()
    db.refresh(saved_plan)

    return serialize_plan(saved_plan)
