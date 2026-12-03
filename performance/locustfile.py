from datetime import date, timedelta
from uuid import uuid4

from locust import HttpUser, between, task


class StudySyncUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        credentials = {
            "email": f"loadtest-{uuid4().hex}@example.com",
            "password": "LoadTest2026!",
        }

        response = self.client.post(
            "/auth/register",
            json=credentials,
        )
        response.raise_for_status()

        response = self.client.post(
            "/auth/login",
            json=credentials,
        )
        response.raise_for_status()

        token = response.json()["access_token"]
        self.client.headers.update({
            "Authorization": f"Bearer {token}"
        })

        for number in range(1, 4):
            response = self.client.post(
                "/tasks/",
                json={
                    "title": f"Performance Task {number}",
                    "course": "COMP425",
                    "due_date": (
                        date.today() + timedelta(days=number)
                    ).isoformat(),
                    "priority": "High",
                    "difficulty": "Medium",
                    "estimated_hours": 2,
                },
            )
            response.raise_for_status()

    @task(4)
    def list_tasks(self):
        self.client.get("/tasks/")

    @task(2)
    def generate_plan(self):
        with self.client.post(
            "/study-plans/generate",
            json={"available_minutes": 120},
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure("Study plan generation failed")
            elif response.elapsed.total_seconds() > 10:
                response.failure("Exceeded 10-second requirement")
            else:
                source = response.json().get("source")
                if source not in ("ai", "fallback"):
                    response.failure("Invalid plan source")
                else:
                    response.success()

    @task(2)
    def list_saved_plans(self):
        self.client.get("/study-plans/")

    @task(1)
    def health_check(self):
        self.client.get("/health")
