
# StudySync AI

## Overview

StudySync AI is an AI-powered academic planning web application designed to help college students organize their courses, assignments, exams, deadlines, and study time in one centralized platform.

The application will analyze a student's academic workload and available study time to generate personalized study plans and recommendations.

## Main Features

* User registration and authentication
* Course management
* Assignment and exam tracking
* Deadline and priority management
* Academic calendar and dashboard
* Student study-time availability
* AI-generated personalized study plans
* Study progress tracking

## Technology Stack

### Frontend

* React
* TypeScript
* Vite
* Tailwind CSS

### Backend

* Python
* FastAPI
* SQLAlchemy

### Database

* PostgreSQL

### Authentication

* JWT authentication
* Argon2 password hashing
* PyJWT
* Pwdlib

### AI (Planned)

* OpenAI API

## System Architecture

```mermaid
flowchart LR
    U[Student] --> F[React Frontend]
    F -->|REST API and JWT| B[FastAPI Backend]
    B --> D[(PostgreSQL Database)]
    B -.-> AI[OpenAI API - Planned]
    AI -.-> B
```

## Project Team

* Kiamely Pereyra
* Massiel Montero

## Project Status

Milestones 5 and 6 - In Progress.

The current application allows students to register, log in, create academic tasks, view saved tasks, and track assignment deadlines.

Authentication uses JWT tokens and secure password hashing. Each user can only access their own academic tasks.

Tasks and user accounts are stored in PostgreSQL through a FastAPI backend and displayed in the React frontend.

AI-generated study plans and additional academic planning features are currently under development.

## Running the Application with Docker

### Requirements

- Docker Desktop
- Git
- Python for local testing and secret generation

### Setup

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
5. Log out when finished.

### Authentication API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register a new account |
| POST | /auth/login | Log in and receive a JWT token |
| GET | /tasks/ | Retrieve the authenticated user's tasks |
| POST | /tasks/ | Create a task for the authenticated user |
| GET | /health | Check backend availability |

Task endpoints require a valid Bearer token.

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

The backend currently has 18 automated tests covering:

- API health checks
- Input validation
- Task creation and retrieval
- User registration and login
- Duplicate account prevention
- Unauthorized access
- Invalid JWT tokens
- Account isolation

Manual testing results for Milestone 4 are documented in `docs/milestone-4/manual-tests.md`.

### Run All Backend Checks

From the project root, run this command in PowerShell:

```powershell
.\run-tests.ps1
```

This runs:

- 18 automated tests using Pytest
- Code quality checks using Ruff
- Type checking using Mypy

### Latest Backend Test Results

| Check | Result |
|-------|--------|
| Pytest | 18 passed |
| Ruff | All checks passed |
| Mypy | No issues found in 6 source files |

All checks must pass before merging changes.

## Project Structure

- `frontend/` - React and TypeScript application
- `backend/app/` - FastAPI application, database models, authentication, and API routes
- `backend/tests/` - Automated backend tests
- `docs/` - Requirements, architecture, and milestone documentation
- `compose.yaml` - Docker Compose configuration
- `.env.example` - Environment variable template

## Current Limitations

- AI-generated study plans are not yet implemented.
- Authentication tokens expire after 60 minutes.
- Refreshing the frontend requires the user to log in again.
- Tasks created before authentication was implemented are not automatically assigned to user accounts.
- Existing databases require a manual schema update.
- Additional academic planning features are still under development.
