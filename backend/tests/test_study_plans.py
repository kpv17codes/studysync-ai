
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


def override_get_db():
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "test-secret-key-only-for-automated-tests",
    )
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)


def create_account(client, email):
    credentials = {
        "email": email,
        "password": "TestPassword123!",
    }

    registration = client.post(
        "/auth/register", json=credentials
    )
    assert registration.status_code == 201

    login = client.post("/auth/login", json=credentials)
    assert login.status_code == 200

    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(client):
    return create_account(client, "planner@example.com")


def add_task(
    client,
    headers,
    title,
    due_date,
    priority="Medium",
    difficulty="Medium",
    estimated_hours=1.0,
):
    response = client.post(
        "/tasks/",
        json={
            "title": title,
            "course": "COMP 425",
            "due_date": due_date,
            "priority": priority,
            "difficulty": difficulty,
            "estimated_hours": estimated_hours,
        },
        headers=headers,
    )
    assert response.status_code == 201


def test_ai_study_plan(client, auth_headers, monkeypatch):
    add_task(client, auth_headers, "Homework", "2026-12-02")
    add_task(client, auth_headers, "Final exam", "2026-12-06")

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: [2, 1],
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 90},
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["source"] == "ai"
    assert data["plan"].count("30 minutes") == 3
    assert data["plan"].splitlines()[0] == (
        "- 30 minutes: Final exam (COMP 425)"
    )


def test_fallback_plan(client, auth_headers, monkeypatch):
    add_task(client, auth_headers, "Homework", "2026-12-02")
    add_task(client, auth_headers, "Final exam", "2026-12-06")

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 45},
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["source"] == "fallback"
    assert data["plan"] == (
        "- 30 minutes: Homework (COMP 425)\n"
        "- 15 minutes: Final exam (COMP 425)"
    )


@pytest.mark.parametrize("minutes", [0, 14, 721])
def test_invalid_study_time(client, auth_headers, minutes):
    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": minutes},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_plan_without_tasks(client, auth_headers):
    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 90},
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_unauthorized_plan(client):
    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 90},
    )

    assert response.status_code == 401


def test_plan_account_isolation(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Private homework", "2026-12-02"
    )

    second_headers = create_account(
        client, "second@example.com"
    )

    add_task(
        client, second_headers, "Second exam", "2026-12-06"
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=second_headers,
    )

    assert response.status_code == 200
    assert "Second exam" in response.json()["plan"]
    assert "Private homework" not in response.json()["plan"]


def test_fallback_respects_priority(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Low priority task",
        "2026-12-06", priority="Low",
    )
    add_task(
        client, auth_headers, "High priority task",
        "2026-12-06", priority="High",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["plan"] == (
        "- 30 minutes: High priority task (COMP 425)"
    )


def test_fallback_respects_difficulty(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Easy assignment",
        "2026-12-06", difficulty="Easy",
    )
    add_task(
        client, auth_headers, "Hard assignment",
        "2026-12-06", difficulty="Hard",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["plan"] == (
        "- 30 minutes: Hard assignment (COMP 425)"
    )


def test_fallback_respects_estimated_hours(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Short assignment",
        "2026-12-06", estimated_hours=0.5,
    )
    add_task(
        client, auth_headers, "Long assignment",
        "2026-12-06", estimated_hours=3.0,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["plan"] == (
        "- 30 minutes: Long assignment (COMP 425)"
    )


def test_plan_does_not_exceed_task_workload(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Short homework",
        "2026-12-06", estimated_hours=0.25,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 60},
        headers=auth_headers,
    )

    assert response.status_code == 200

    plan = response.json()["plan"]

    assert "- 15 minutes: Short homework" in plan
    assert "Unused study time: 45 minutes." in plan
    assert plan.count("Short homework") == 1


def test_plan_respects_available_time(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Large project",
        "2026-12-06", estimated_hours=5.0,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 75},
        headers=auth_headers,
    )

    assert response.status_code == 200

    plan = response.json()["plan"]

    assert plan.count("30 minutes") == 2
    assert plan.count("15 minutes") == 1
    assert "Unused study time" not in plan


def test_fallback_prioritizes_earlier_deadline(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Later project",
        "2026-12-08", priority="High",
    )
    add_task(
        client, auth_headers, "Earlier homework",
        "2026-12-02", priority="Low",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["plan"] == (
        "- 30 minutes: Earlier homework (COMP 425)"
    )


def test_ai_receives_task_attributes(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Final project",
        "2026-12-06",
        priority="High",
        difficulty="Hard",
        estimated_hours=3.5,
    )

    def mock_generate(prompt, task_count):
        assert "priority High" in prompt
        assert "difficulty Hard" in prompt
        assert "estimated hours 3.5" in prompt
        assert "2026-12-06" in prompt
        assert "60 minutes" in prompt
        assert task_count == 1
        return [1]

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        mock_generate,
    )

    response = client.post(
        "/study-plans/generate",
        json={"available_minutes": 60},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["source"] == "ai"


def test_schedule_with_availability_periods(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Final project",
        "2026-12-06", estimated_hours=3.0,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": "2026-12-02",
                    "start_time": "09:00",
                    "end_time": "10:00",
                },
                {
                    "date": "2026-12-03",
                    "start_time": "14:00",
                    "end_time": "14:45",
                },
            ]
        },
        headers=auth_headers,
    )

    assert response.status_code == 200

    plan = response.json()["plan"]

    assert "2026-12-02 | 09:00 - 10:00" in plan
    assert "2026-12-03 | 14:00 - 14:45" in plan
    assert "09:00 - 09:30" in plan
    assert "09:30 - 10:00" in plan
    assert "14:00 - 14:30" in plan
    assert "14:30 - 14:45" in plan
    assert "Unused study time" not in plan


def test_schedule_rejects_overlapping_periods(
    client, auth_headers
):
    response = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": "2026-12-02",
                    "start_time": "09:00",
                    "end_time": "11:00",
                },
                {
                    "date": "2026-12-02",
                    "start_time": "10:00",
                    "end_time": "12:00",
                },
            ]
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_schedule_respects_short_time_window(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Homework",
        "2026-12-06", estimated_hours=2.0,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": "2026-12-02",
                    "start_time": "09:00",
                    "end_time": "09:20",
                }
            ]
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "09:00 - 09:20" in response.json()["plan"]
    assert "[20 minutes]" in response.json()["plan"]
    assert "[30 minutes]" not in response.json()["plan"]


def test_schedule_respects_workload_with_periods(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Short assignment",
        "2026-12-06", estimated_hours=0.25,
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    response = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": "2026-12-02",
                    "start_time": "09:00",
                    "end_time": "10:00",
                }
            ]
        },
        headers=auth_headers,
    )

    assert response.status_code == 200

    plan = response.json()["plan"]

    assert "09:00 - 09:15" in plan
    assert "Unused study time: 45 minutes." in plan
    assert plan.count("Short assignment") == 1



def test_generated_plan_is_saved(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Final project",
        "2026-12-06",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    generated = client.post(
        "/study-plans/generate",
        json={"available_minutes": 60},
        headers=auth_headers,
    )

    assert generated.status_code == 200

    response = client.get(
        "/study-plans/",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0] == generated.json()


def test_retrieve_individual_saved_plan(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Homework",
        "2026-12-06",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    generated = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert generated.status_code == 200
    plan_id = generated.json()["id"]

    response = client.get(
        f"/study-plans/{plan_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json() == generated.json()


def test_saved_plan_account_isolation(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Private assignment",
        "2026-12-06",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    generated = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    assert generated.status_code == 200
    plan_id = generated.json()["id"]

    second_headers = create_account(
        client, "second-planner@example.com"
    )

    response = client.get(
        "/study-plans/",
        headers=second_headers,
    )

    assert response.status_code == 200
    assert response.json() == []

    response = client.get(
        f"/study-plans/{plan_id}",
        headers=second_headers,
    )

    assert response.status_code == 404


def test_saved_plans_require_authentication(client):
    response = client.get("/study-plans/")
    assert response.status_code == 401

    response = client.get("/study-plans/1")
    assert response.status_code == 401


def test_saved_plan_history(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Final exam",
        "2026-12-06",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: None,
    )

    first = client.post(
        "/study-plans/generate",
        json={"available_minutes": 30},
        headers=auth_headers,
    )

    second = client.post(
        "/study-plans/generate",
        json={"available_minutes": 60},
        headers=auth_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    response = client.get(
        "/study-plans/",
        headers=auth_headers,
    )

    assert response.status_code == 200

    plans = response.json()

    assert len(plans) == 2
    assert plans[0]["id"] == second.json()["id"]
    assert plans[1]["id"] == first.json()["id"]


def test_saved_plan_preserves_availability(
    client, auth_headers, monkeypatch
):
    add_task(
        client, auth_headers, "Study session",
        "2026-12-06",
    )

    monkeypatch.setattr(
        "app.study_plans.generate_study_plan",
        lambda prompt, task_count: [1],
    )

    generated = client.post(
        "/study-plans/generate",
        json={
            "availability_periods": [
                {
                    "date": "2026-12-02",
                    "start_time": "09:00",
                    "end_time": "10:00",
                }
            ]
        },
        headers=auth_headers,
    )

    assert generated.status_code == 200

    plan_id = generated.json()["id"]

    response = client.get(
        f"/study-plans/{plan_id}",
        headers=auth_headers,
    )

    assert response.status_code == 200

    plan = response.json()

    assert plan["source"] == "ai"
    assert plan["available_minutes"] == 60
    assert plan["availability_periods"] == [
        {
            "date": "2026-12-02",
            "start_time": "09:00:00",
            "end_time": "10:00:00",
        }
    ]
    assert plan["created_at"]
