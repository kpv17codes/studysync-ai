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


def register_and_login(client, email, password):
    credentials = {
        "email": email,
        "password": password,
    }

    registration = client.post("/auth/register", json=credentials)
    assert registration.status_code == 201

    response = client.post("/auth/login", json=credentials)
    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(client):
    return register_and_login(
        client,
        "test@example.com",
        "TestPassword123!",
    )


@pytest.fixture
def second_user_headers(client):
    return register_and_login(
        client,
        "second@example.com",
        "TestPassword456!",
    )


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


def test_account_isolation(
    client, auth_headers, second_user_headers
):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    response = client.get(
        "/tasks/", headers=second_user_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_default_task_attributes(client, auth_headers):
    response = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["priority"] == "Medium"
    assert response.json()["difficulty"] == "Medium"
    assert response.json()["estimated_hours"] == 1.0


def test_create_task_with_attributes(client, auth_headers):
    task = {
        **sample_task(),
        "priority": "High",
        "difficulty": "Hard",
        "estimated_hours": 4.5,
    }

    response = client.post(
        "/tasks/", json=task, headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["priority"] == "High"
    assert response.json()["difficulty"] == "Hard"
    assert response.json()["estimated_hours"] == 4.5


def test_update_task(client, auth_headers):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    updated_task = {
        "title": "Study for final exam",
        "course": "COMP 425",
        "due_date": "2026-12-06",
        "priority": "High",
        "difficulty": "Hard",
        "estimated_hours": 5.0,
    }

    response = client.put(
        f"/tasks/{task_id}",
        json=updated_task,
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": task_id,
        **updated_task,
    }

    tasks = client.get("/tasks/", headers=auth_headers)

    assert tasks.status_code == 200
    assert tasks.json() == [response.json()]


def test_delete_task(client, auth_headers):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}", headers=auth_headers
    )

    assert response.status_code == 204
    assert response.content == b""

    tasks = client.get("/tasks/", headers=auth_headers)

    assert tasks.status_code == 200
    assert tasks.json() == []


def test_update_nonexistent_task(client, auth_headers):
    response = client.put(
        "/tasks/999",
        json=sample_task(),
        headers=auth_headers,
    )

    assert response.status_code == 404


def test_delete_nonexistent_task(client, auth_headers):
    response = client.delete(
        "/tasks/999", headers=auth_headers
    )

    assert response.status_code == 404


def test_update_without_authentication(client):
    response = client.put(
        "/tasks/1", json=sample_task()
    )

    assert response.status_code == 401


def test_delete_without_authentication(client):
    response = client.delete("/tasks/1")

    assert response.status_code == 401


def test_cannot_update_another_users_task(
    client, auth_headers, second_user_headers
):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            **sample_task(),
            "title": "Unauthorized change",
        },
        headers=second_user_headers,
    )

    assert response.status_code == 404

    tasks = client.get("/tasks/", headers=auth_headers)

    assert tasks.status_code == 200
    assert tasks.json() == [created.json()]


def test_cannot_delete_another_users_task(
    client, auth_headers, second_user_headers
):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=second_user_headers,
    )

    assert response.status_code == 404

    tasks = client.get("/tasks/", headers=auth_headers)

    assert tasks.status_code == 200
    assert tasks.json() == [created.json()]


def test_update_with_invalid_hours(client, auth_headers):
    created = client.post(
        "/tasks/", json=sample_task(), headers=auth_headers
    )
    assert created.status_code == 201

    task_id = created.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            **sample_task(),
            "estimated_hours": -2,
        },
        headers=auth_headers,
    )

    assert response.status_code == 422

    tasks = client.get("/tasks/", headers=auth_headers)

    assert tasks.status_code == 200
    assert tasks.json() == [created.json()]