
import pytest
from pydantic import ValidationError

from app.tasks import TaskCreate


def sample_task():
    return {
        "title": "Final Project",
        "course": "COMP 425",
        "due_date": "2026-12-06",
    }


@pytest.mark.parametrize(
    "due_date",
    [
        "2026-02-30",
        "12/06/2026",
        "2026-13-01",
    ],
)
def test_invalid_due_date(due_date):
    with pytest.raises(ValidationError):
        TaskCreate(
            **{**sample_task(), "due_date": due_date}
        )


def test_valid_leap_year_date():
    task = TaskCreate(
        **{**sample_task(), "due_date": "2028-02-29"}
    )

    assert task.due_date == "2028-02-29"


@pytest.mark.parametrize("field", ["title", "course"])
def test_whitespace_only_field(field):
    with pytest.raises(ValidationError):
        TaskCreate(
            **{**sample_task(), field: "   "}
        )


def test_task_text_is_trimmed():
    task = TaskCreate(
        title="  Final Project  ",
        course="  COMP 425  ",
        due_date="2026-12-06",
    )

    assert task.title == "Final Project"
    assert task.course == "COMP 425"


@pytest.mark.parametrize(
    "hours",
    [
        float("inf"),
        float("-inf"),
        float("nan"),
    ],
)
def test_nonfinite_estimated_hours(hours):
    with pytest.raises(ValidationError):
        TaskCreate(
            **sample_task(),
            estimated_hours=hours,
        )
