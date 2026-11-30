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


@pytest.fixture
def auth_headers(client):
    credentials = {
        "email": "test@example.com",
        "password": "TestPassword123!",
    }

    registration = client.post("/auth/register", json=credentials)
    assert registration.status_code == 201

    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def sample_task():
    return {
        "title": "Finish homework",
        "course": "COMP 425",
        "due_date": "2026-11-13",
    }


def test_create_task(client, auth_headers):
    response = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Finish homework"


def test_get_tasks(client, auth_headers):
    client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )

    response = client.get("/tasks/", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["course"] == "COMP 425"


def test_create_task_without_title(client, auth_headers):
    task = sample_task()
    task["title"] = ""

    response = client.post(
        "/tasks/", json=task, headers=auth_headers
    )

    assert response.status_code == 422


def test_create_task_without_course(client, auth_headers):
    task = sample_task()
    task["course"] = ""

    response = client.post(
        "/tasks/", json=task, headers=auth_headers
    )

    assert response.status_code == 422


def test_create_multiple_tasks(client, auth_headers):
    client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )

    response = client.get("/tasks/", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_create_task_missing_course_field(client, auth_headers):
    task = sample_task()
    del task["course"]

    response = client.post(
        "/tasks/", json=task, headers=auth_headers
    )

    assert response.status_code == 422


def test_unauthenticated_access(client):
    response = client.get("/tasks/")
    assert response.status_code == 401


def test_duplicate_registration(client):
    credentials = {
        "email": "duplicate@example.com",
        "password": "TestPassword123!",
    }

    first = client.post("/auth/register", json=credentials)
    second = client.post("/auth/register", json=credentials)

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_login(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/tasks/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_account_isolation(client, auth_headers):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    credentials = {
        "email": "second@example.com",
        "password": "TestPassword456!",
    }

    registration = client.post("/auth/register", json=credentials)
    assert registration.status_code == 201

    login = client.post("/auth/login", json=credentials)
    assert login.status_code == 200

    token = login.json()["access_token"]

    response = client.get(
        "/tasks/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == []