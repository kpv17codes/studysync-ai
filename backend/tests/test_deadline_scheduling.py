
import pytest
from test_study_plans import add_task

pytest_plugins = ["test_study_plans"]


@pytest.mark.parametrize("ai_order", [None, [1]])
@pytest.mark.parametrize(
    "study_date, expected",
    [
        ("2026-12-05", True),
        ("2026-12-06", True),
        ("2026-12-07", False),
    ],
)
def test_schedule_respects_deadline(
    client, auth_headers, monkeypatch,
    ai_order, study_date, expected,
):
    add_task(
        client,
        auth_headers,
        "Final Project",
        "2026-12-06",
        estimated_hours=1.0,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: ai_order,
    )

    response = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": study_date,
                    "start_time": "09:00",
                    "end_time": "10:00",
                }
            ]
        },
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()
    plan = data["plan"]

    assert data["source"] == (
        "ai" if ai_order is not None else "fallback"
    )

    if expected:
        assert plan.count("Final Project") == 2
        assert "09:00 - 09:30" in plan
        assert "09:30 - 10:00" in plan
        assert "Unused study time" not in plan
    else:
        assert "Final Project" not in plan
        assert "Unused study time: 60 minutes." in plan
