
from datetime import date, time

import pytest
from pydantic import ValidationError

from app.availability import (
    AvailabilityPeriod,
    validate_availability,
)
from app.study_plans import StudyPlanRequest


def make_period(start, end, day="2026-12-02"):
    return AvailabilityPeriod(
        date=date.fromisoformat(day),
        start_time=time.fromisoformat(start),
        end_time=time.fromisoformat(end),
    )


def test_valid_availability_period():
    period = make_period("09:00", "11:00")
    assert period.duration_minutes == 120


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("11:00", "09:00"),
        ("09:00", "09:00"),
        ("09:00:30", "11:00"),
        ("09:00+00:00", "11:00+00:00"),
    ],
)
def test_invalid_availability_period(start, end):
    with pytest.raises(ValidationError):
        make_period(start, end)


def test_overlapping_periods():
    periods = [
        make_period("09:00", "11:00"),
        make_period("10:00", "12:00"),
    ]

    with pytest.raises(ValueError, match="overlap"):
        validate_availability(periods)


def test_adjacent_periods():
    periods = [
        make_period("09:00", "11:00"),
        make_period("11:00", "12:00"),
    ]

    assert validate_availability(periods) == periods


def test_periods_on_different_dates():
    periods = [
        make_period("09:00", "11:00", "2026-12-02"),
        make_period("09:00", "11:00", "2026-12-03"),
    ]

    assert validate_availability(periods) == periods


def test_periods_sorted_chronologically():
    first = make_period("09:00", "10:00")
    second = make_period("14:00", "15:00")

    assert validate_availability(
        [second, first]
    ) == [first, second]


def test_total_available_minutes():
    request = StudyPlanRequest(
        availability_periods=[
            make_period("09:00", "11:00"),
            make_period("14:00", "15:30"),
        ]
    )

    assert request.total_minutes == 210


def test_legacy_available_minutes():
    request = StudyPlanRequest(available_minutes=90)
    assert request.total_minutes == 90


def test_missing_availability():
    with pytest.raises(ValidationError):
        StudyPlanRequest()


def test_conflicting_availability_inputs():
    with pytest.raises(ValidationError):
        StudyPlanRequest(
            available_minutes=60,
            availability_periods=[
                make_period("09:00", "10:00")
            ],
        )


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("09:00", "09:10"),
        ("07:00", "20:00"),
    ],
)
def test_invalid_total_availability(start, end):
    with pytest.raises(ValidationError):
        StudyPlanRequest(
            availability_periods=[
                make_period(start, end)
            ]
        )
