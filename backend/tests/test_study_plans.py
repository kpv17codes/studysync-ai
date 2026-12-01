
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


def add_task(client, headers, title, due_date):
    response = client.post(
        "/tasks/",
        json={
            "title": title,
            "course": "COMP 425",
            "due_date": due_date,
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
