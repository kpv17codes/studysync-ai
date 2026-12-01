import pytest
from pydantic import ValidationError

from app.tasks import TaskCreate


def sample_task():
    return {
        "title": "Study for Exam",
        "course": "COMP 343",
        "due_date": "2026-11-10",
    }


def test_valid_task():
    task = TaskCreate(**sample_task())
    assert task.title == "Study for Exam"


def test_single_character_title():
    task = TaskCreate(
        **{**sample_task(), "title": "A"}
    )
    assert task.title == "A"


def test_empty_title():
    with pytest.raises(ValidationError):
        TaskCreate(
            **{**sample_task(), "title": ""}
        )


def test_single_character_course():
    task = TaskCreate(
        **{**sample_task(), "course": "A"}
    )
    assert task.course == "A"


def test_empty_course():
    with pytest.raises(ValidationError):
        TaskCreate(
            **{**sample_task(), "course": ""}
        )


def test_missing_due_date():
    with pytest.raises(ValidationError):
        TaskCreate(
            title="Homework",
            course="COMP 343",
        )


def test_default_attributes():
    task = TaskCreate(**sample_task())

    assert task.priority == "Medium"
    assert task.difficulty == "Medium"
    assert task.estimated_hours == 1.0


@pytest.mark.parametrize("priority", ["Low", "Medium", "High"])
def test_valid_priority(priority):
    task = TaskCreate(
        **sample_task(),
        priority=priority,
    )

    assert task.priority == priority


def test_invalid_priority():
    with pytest.raises(ValidationError):
        TaskCreate(
            **sample_task(),
            priority="Urgent",
        )


@pytest.mark.parametrize("difficulty", ["Easy", "Medium", "Hard"])
def test_valid_difficulty(difficulty):
    task = TaskCreate(
        **sample_task(),
        difficulty=difficulty,
    )

    assert task.difficulty == difficulty


def test_invalid_difficulty():
    with pytest.raises(ValidationError):
        TaskCreate(
            **sample_task(),
            difficulty="Impossible",
        )


@pytest.mark.parametrize("hours", [0.5, 1.0, 4.5, 10.0])
def test_valid_estimated_hours(hours):
    task = TaskCreate(
        **sample_task(),
        estimated_hours=hours,
    )

    assert task.estimated_hours == hours


@pytest.mark.parametrize("hours", [0, -1, -4.5])
def test_invalid_estimated_hours(hours):
    with pytest.raises(ValidationError):
        TaskCreate(
            **sample_task(),
            estimated_hours=hours,
        )