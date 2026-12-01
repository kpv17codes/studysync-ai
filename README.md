
# StudySync AI

## Overview

StudySync AI is an AI-powered academic planning web application designed to help college students organize their courses, assignments, exams, deadlines, and study time in one centralized platform.

The application uses a student's academic tasks, deadlines, and available study time to generate personalized study schedules.

## Main Features

### Implemented

- User registration and authentication
- Account-specific academic tasks
- Assignment and exam tracking
- Deadline management
- Academic dashboard
- Study-time availability
- AI-assisted task prioritization
- Automatic study schedule generation
- Deadline-based fallback scheduling

### Planned or In Development

- Course management
- Advanced task priority management
- Academic calendar
- Study progress tracking
- Saved study plans
- Task difficulty and estimated study hours

## Technology Stack

### Frontend

- React
- TypeScript
- Vite
- CSS

### Backend

- Python
- FastAPI
- SQLAlchemy

### Database

- PostgreSQL

### Authentication

- JWT authentication
- Argon2 password hashing
- PyJWT
- Pwdlib

### Artificial Intelligence

- Ollama
- Llama 3.2 1B
- Structured JSON responses
- Rule-based fallback scheduling

### Development and Testing

- Docker
- Docker Compose
- GitHub Actions
- Pytest
- Ruff
- Mypy

## System Architecture

```mermaid
flowchart LR
    U[Student] --> F[React Frontend]
    F -->|REST API and JWT| B[FastAPI Backend]
    B --> D[(PostgreSQL Database)]
    B --> AI[Ollama - Llama 3.2 1B]
    AI -->|Task Priorities| B
    B --> S[Study Schedule Generator]
    S --> B
```

## Project Team

- Kiamely Pereyra
- Massiel Montero

## Project Status

Milestones 5 and 6 - In Progress.

The application currently allows students to register, log in, create academic tasks, view saved tasks, track deadlines, and generate personalized study schedules.

Authentication uses JWT tokens and secure password hashing. Each user can only access their own academic tasks.

Tasks and user accounts are stored in PostgreSQL through a FastAPI backend and displayed in the React frontend.

The AI study planner uses Ollama to prioritize academic tasks. The backend validates the AI response and calculates study sessions based on the student's available time.

## AI Study Planner

The original project design proposed using the OpenAI API. During implementation, the team switched to Ollama to support local AI processing without paid API access.

The Llama 3.2 1B model was selected after testing the performance of larger models on local hardware.

### Planning Process

1. Retrieve the authenticated user's academic tasks.
2. Send task titles and deadlines to the local AI model.
3. Request task priorities using a structured JSON response.
4. Validate that each task appears exactly once.
5. Generate study sessions based on the available time.
6. Display the completed schedule on the dashboard.

Study sessions are generated in blocks of up to 30 minutes. The total scheduled time matches the student's requested availability.

### Fallback Mechanism

If Ollama is unavailable, exceeds the configured request timeout, or returns an invalid response, the backend automatically generates a schedule based on task deadlines.

The frontend identifies whether the schedule uses AI-generated priorities or fallback scheduling.

Existing academic tasks are not modified or deleted during plan generation.

## Running the Application with Docker

### Requirements

- Docker Desktop
- Git
- Python for local testing and secret generation
- Ollama for AI functionality

### AI Setup

Install Ollama from:

https://ollama.com/download

Download the required model:

```bash
ollama pull llama3.2:1b
```

Start Ollama if it is not already running:

```bash
ollama serve
```

The backend connects to Ollama through:

```text
http://host.docker.internal:11434
```

If Ollama is unavailable, the application can still generate deadline-based study schedules.

### Application Setup

1. Clone the repository.
2. Copy `.env.example` to `.env`.
3. Replace the placeholder database passwords with your local password.
4. Generate a JWT secret using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

5. Copy the generated value into `JWT_SECRET_KEY` in your `.env` file.
6. Start Docker Desktop.
7. From the project root, run:

```bash
docker compose up --build -d
```

Never commit the `.env` file or share database passwords and JWT secrets.

### Updating an Existing Database

If the application was previously used during Milestone 4, the existing database requires an update to support user-specific tasks.

After starting the containers and confirming that the backend has created the users table, run:

```bash
docker compose exec db psql -U studysync -d studysync -c "ALTER TABLE tasks ADD COLUMN IF NOT EXISTS user_id INTEGER REFERENCES users(id);"
```

```bash
docker compose exec db psql -U studysync -d studysync -c "CREATE INDEX IF NOT EXISTS ix_tasks_user_id ON tasks(user_id);"
```

Existing tasks are preserved but are not automatically assigned to newly registered accounts.

Fresh installations do not require this manual database update.

### Application URLs

- Frontend: http://localhost:5173/
- Backend API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Using the Application

1. Open the frontend.
2. Register using an email address and a password of at least eight characters.
3. Log in using the registered credentials.
4. Create and view academic tasks.
5. Enter available study time in minutes.
6. Select Generate Study Plan.
7. Review the generated study schedule.
8. Log out when finished.

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register a new account |
| POST | /auth/login | Log in and receive a JWT token |
| GET | /tasks/ | Retrieve the authenticated user's tasks |
| POST | /tasks/ | Create a task for the authenticated user |
| POST | /study-plans/generate | Generate a personalized study schedule |
| GET | /health | Check backend availability |

Task and study plan endpoints require a valid Bearer token.

### Study Plan Request Example

```json
{
  "available_minutes": 90
}
```

### Study Plan Response Example

```json
{
  "plan": "- 30 minutes: Complete capstone presentation (COMP 492)\n- 30 minutes: Study for final exam (Software Engineering)\n- 30 minutes: Complete capstone presentation (COMP 492)",
  "source": "ai"
}
```

The source field identifies whether AI-assisted or fallback scheduling was used.

### Stop the Application

```bash
docker compose down
```

PostgreSQL data persists in a Docker volume.

## Testing

From the `backend` directory, run:

```bash
python -m pip install -r requirements.txt
```

The backend currently has 26 automated tests covering:

- API health checks
- Input validation
- Task creation and retrieval
- User registration and login
- Duplicate account prevention
- Unauthorized access
- Invalid JWT tokens
- Account isolation
- AI-assisted study plan generation
- Fallback scheduling
- Invalid study-time availability
- Study plan generation without tasks
- Study plan account isolation

The study planner endpoint tests use simulated AI responses so they can run locally and through GitHub Actions without requiring Ollama.

Manual testing results for Milestone 4 are documented in `docs/milestone-4/manual-tests.md`.

### Run All Backend Checks

From the project root, run this command in PowerShell:

```powershell
.\run-tests.ps1
```

This runs:

- 26 automated tests using Pytest
- Code quality checks using Ruff
- Type checking using Mypy

### Latest Backend Test Results

| Check | Result |
|-------|--------|
| Pytest | 26 passed |
| Ruff | All checks passed |
| Mypy | No issues found in 8 source files |

One nonblocking dependency deprecation warning was reported.

All checks must pass before merging changes.

### Manual AI Integration Testing

The AI study planner was tested through Swagger UI and the React dashboard.

Verified functionality includes:

- Successful local AI task prioritization
- Generation of a 90-minute study schedule
- Automatic fallback scheduling
- Display of AI-generated schedules on the frontend
- Identification of the scheduling source

A direct structured-output test using two tasks completed in approximately 1.5 seconds on the development computer.

Performance may vary depending on hardware, model loading time, and the number of academic tasks.

## Project Structure

- `frontend/` - React and TypeScript application
- `backend/app/` - FastAPI application, database models, authentication, and API routes
- `backend/app/study_planner.py` - Ollama integration and AI response validation
- `backend/app/study_plans.py` - Study schedule generation endpoint
- `backend/tests/` - Automated backend tests
- `docs/` - Requirements, architecture, and milestone documentation
- `compose.yaml` - Docker Compose configuration
- `.env.example` - Environment variable template

## Current Limitations

- Generated study plans are not yet stored permanently.
- Task difficulty and estimated study hours are not yet included in scheduling.
- Study sessions use a maximum duration of 30 minutes.
- AI performance depends on local hardware and model availability.
- Larger task lists require additional AI performance testing.
- The AI response parser requires additional dedicated automated tests.
- Authentication tokens expire after 60 minutes.
- Refreshing the frontend requires the user to log in again.
- Tasks created before authentication was implemented are not automatically assigned to user accounts.
- Existing databases require a manual schema update.
- Additional academic planning features are still under development.
