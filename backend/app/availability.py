
from datetime import date, time
from itertools import pairwise

from pydantic import BaseModel, model_validator


class AvailabilityPeriod(BaseModel):
    date: date
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def validate_period(self):
        if self.start_time.tzinfo or self.end_time.tzinfo:
            raise ValueError("Use local times without timezone offsets.")

        if self.start_time >= self.end_time:
            raise ValueError(
                "End time must be after start time."
            )

        if any(
            (value.second or value.microsecond)
            for value in (self.start_time, self.end_time)
        ):
            raise ValueError("Use hours and minutes only.")

        return self

    @property
    def duration_minutes(self) -> int:
        start = (
            self.start_time.hour * 60
            + self.start_time.minute
        )

        end = (
            self.end_time.hour * 60
            + self.end_time.minute
        )

        return end - start


def validate_availability(
    periods: list[AvailabilityPeriod],
) -> list[AvailabilityPeriod]:
    ordered = sorted(
        periods,
        key=lambda period: (
            period.date,
            period.start_time,
        ),
    )

    for previous, current in pairwise(ordered):
        if (
            previous.date == current.date
            and current.start_time < previous.end_time
        ):
            raise ValueError(
                "Availability periods cannot overlap."
            )

    return ordered
