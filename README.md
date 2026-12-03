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
- Task creation, editing, and deletion
- Task priority levels (Low, Medium, High)
- Task difficulty levels (Easy, Medium, Hard)
- Estimated study hours
- Multiple dated study availability periods with start and end times
- Availability validation and overlap prevention
- Deadline-aware scheduling for dated availability periods
- Strict task date and workload validation
- Automatic study plan storage and account-specific plan history
- AI-assisted task prioritization
- Automatic study schedule generation
- Deadline-based fallback scheduling
- Monthly academic calendar with color-coded task deadlines
- Month navigation, today highlighting, and selected-date task details
- Responsive dashboard and calendar interface
- Task deletion confirmation

### Planned or In Development

- Course management
- Study progress tracking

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
- Vitest
- React Testing Library
- jsdom
- ESLint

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

Milestones 5 and 6 — application implementation and local verification completed; final submission and pull request verification pending.

The application currently allows students to register, log in, create, view, edit, and delete academic tasks, track deadlines in a monthly academic calendar, and generate personalized study schedules.

Students can assign priority levels, difficulty levels, and estimated study hours to individual tasks.

Authentication uses JWT tokens and secure password hashing. Each user can only access, modify, and delete their own academic tasks.

Tasks, user accounts, and generated study plans are stored in PostgreSQL through a FastAPI backend and displayed in the React frontend.

The AI study planner uses Ollama to prioritize academic tasks. The backend validates the AI response and calculates study sessions based on the student's available time.

## Task Management

Students can manage academic tasks directly from the dashboard.

Each task contains:

- Task title
- Course
- Due date
- Priority
- Difficulty
- Estimated study hours

### Default Task Values

| Attribute | Default |
|-----------|---------|
| Priority | Medium |
| Difficulty | Medium |
| Estimated study hours | 1.0 |

Students can edit existing tasks without creating duplicate entries. Task deletion requires confirmation to prevent accidental removal.

All task operations require authentication. Users cannot access, modify, or delete tasks belonging to another account.

Task information is stored permanently in PostgreSQL.

## Academic Calendar

The dashboard includes a monthly calendar that displays the authenticated user's academic tasks on their due dates.

- Navigate to previous and next months, including across year boundaries.
- Return to the current date using the Today button.
- View color-coded priorities: red for High, yellow for Medium, and green for Low.
- Select a date to view task titles, courses, priorities, difficulty levels, and estimated study hours.
- View up to two task titles per calendar cell, with an additional task count when needed.
- Automatically reflect task creation, editing, and deletion using the existing task state.

The calendar reuses the existing task API and does not require a new database table or additional API requests. Tasks remain available after logging in again because they are stored in PostgreSQL.

The calendar displays task deadlines, not generated study sessions. Responsive styling was adjusted to fit a 393-pixel mobile viewport.

## AI Study Planner

The original project design proposed using the OpenAI API. During implementation, the team switched to Ollama to support local AI processing without paid API access.

The Llama 3.2 1B model was selected after testing the performance of larger models on local hardware.

### Planning Process

1. Retrieve the authenticated user's academic tasks.
2. Send task titles, courses, deadlines, priorities, difficulty levels, estimated study hours, and availability to the local AI model.
3. Request task priorities using a structured JSON response.
4. Validate that generation completed successfully and that the response contains a JSON array of integer task identifiers, each appearing exactly once.
5. Generate study sessions based on the available time.
6. Save the generated schedule and its metadata in PostgreSQL.
7. Display the completed schedule on the dashboard.

Study sessions are generated in blocks of up to 30 minutes. The total scheduled time does not exceed the student's requested availability or estimated task workloads (rounded up to whole minutes). Dated sessions are scheduled only on or before the corresponding task deadline. Unused time is reported when no eligible workload remains in the available periods. The scheduler uses round-robin allocation in ranked task order; it does not guarantee that every task will be completed before its deadline.

### Availability and Saved Plans

Students can enter multiple dates and local start and end times. Periods must not overlap, must end after they start, and must total between 15 and 720 minutes. Sessions stay within the supplied periods. The API also supports the original minutes-only request.

Each generated plan is saved with its owner, scheduling source, available minutes, availability periods, and creation timestamp. Students can retrieve their own saved plans, newest first, after logging in again. Historical plans are snapshots and are not automatically updated when tasks change.

### Fallback Mechanism

If Ollama is unavailable, encounters a request timeout, or returns an invalid response detected by the backend, the application generates a schedule using deadline order, with priority, difficulty, and estimated study hours as tie-breakers. Both AI-assisted and fallback schedules use the same workload-limited, deadline-aware session generator. The Ollama request uses an eight-second socket timeout; this is not a guaranteed end-to-end response time.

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

```bash
git clone https://github.com/kpv17codes/studysync-ai.git
cd studysync-ai
```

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

Existing databases created during earlier milestones require a schema update to support user-specific tasks, priority, difficulty, and estimated study hours.

Back up important database data before performing a schema update.

Start the database container:

```bash
docker compose up -d db
```

Wait until the database is ready before running the following commands.

Create the users table if it does not already exist:

```bash
docker compose exec db psql -U studysync -d studysync -c "CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, email VARCHAR(255) UNIQUE NOT NULL, hashed_password VARCHAR(255) NOT NULL);"
```

Add the required task attributes:

```bash
docker compose exec db psql -U studysync -d studysync -c "ALTER TABLE tasks ADD COLUMN IF NOT EXISTS user_id INTEGER REFERENCES users(id), ADD COLUMN IF NOT EXISTS priority VARCHAR(20) NOT NULL DEFAULT 'Medium', ADD COLUMN IF NOT EXISTS difficulty VARCHAR(20) NOT NULL DEFAULT 'Medium', ADD COLUMN IF NOT EXISTS estimated_hours DOUBLE PRECISION NOT NULL DEFAULT 1.0;"
```

Create the user ID index:

```bash
docker compose exec db psql -U studysync -d studysync -c "CREATE INDEX IF NOT EXISTS ix_tasks_user_id ON tasks(user_id);"
```

Rebuild and start the application:

```bash
docker compose up --build -d
```

The backend creates the new `study_plans` table at startup if it does not exist. Existing tables are not automatically migrated by SQLAlchemy.

Existing tasks are preserved but are not automatically assigned to newly registered accounts.

Fresh installations do not require this manual database update.

### Docker Build Optimization

The frontend includes a `.dockerignore` file that excludes local dependencies, build artifacts, Git files, and log files from the Docker build context.

This reduces unnecessary file transfers during Docker builds and prevents local Node.js dependencies from being copied into the container.

### Application URLs

- Frontend: http://localhost:5173/
- Backend API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Using the Application

1. Open the frontend.
2. Register using an email address and a password of at least eight characters.
3. Log in using the registered credentials.
4. Enter a task title, course, and due date.
5. Select the task priority and difficulty.
6. Enter the estimated study hours.
7. Select Add Task.
8. View, edit, or delete existing tasks from the dashboard.
9. Open the Academic Calendar, navigate between months, and select a date to view its tasks.
10. Add one or more availability periods with a date, start time, and end time.
11. Select Generate Study Plan.
12. Review the generated study schedule and its scheduling source.
13. Open Saved Study Plans and select View plan to review an earlier schedule.
14. Log out when finished.

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /auth/register | Register a new account |
| POST | /auth/login | Log in and receive a JWT token |
| GET | /tasks/ | Retrieve the authenticated user's tasks |
| POST | /tasks/ | Create a task |
| PUT | /tasks/{task_id} | Update an existing task |
| DELETE | /tasks/{task_id} | Delete an existing task |
| POST | /study-plans/generate | Generate and save a personalized study schedule |
| GET | /study-plans/ | Retrieve the authenticated user's saved plans |
| GET | /study-plans/{plan_id} | Retrieve an individual saved plan owned by the user |
| GET | /health | Check backend availability |

Task and study plan endpoints require a valid Bearer token.

### Task Request Example

```json
{
  "title": "Complete Machine Learning Project",
  "course": "DATA 434",
  "due_date": "2026-12-07",
  "priority": "High",
  "difficulty": "Hard",
  "estimated_hours": 4.5
}
```

### Task Response Example

```json
{
  "id": 1,
  "title": "Complete Machine Learning Project",
  "course": "DATA 434",
  "due_date": "2026-12-07",
  "priority": "High",
  "difficulty": "Hard",
  "estimated_hours": 4.5
}
```

### Task Validation

- Task titles and course names are trimmed and must not be empty or whitespace-only.
- Task titles and course names cannot exceed 255 characters.
- A due date is required and must be a valid calendar date in YYYY-MM-DD format.
- Priority must be Low, Medium, or High.
- Difficulty must be Easy, Medium, or Hard.
- Estimated study hours must be finite and greater than zero.
- Users must be authenticated to manage tasks.
- Users can only manage tasks associated with their own accounts.

### Study Plan Request Example

```json
{
  "availability_periods": [
    {"date": "2026-12-02", "start_time": "09:00", "end_time": "10:00"}
  ]
}
```

The legacy request `{"available_minutes": 90}` is also supported. Do not supply both formats in the same request.

### Study Plan Response Example

Illustrative response:

```json
{
  "id": 1,
  "plan": "2026-12-02 | 09:00 - 10:00\n- 09:00 - 09:30: Final project (COMP 425) [30 minutes]\n- 09:30 - 10:00: Final project (COMP 425) [30 minutes]",
  "source": "ai",
  "available_minutes": 60,
  "availability_periods": [
    {"date": "2026-12-02", "start_time": "09:00:00", "end_time": "10:00:00"}
  ],
  "created_at": "2026-12-01T23:08:07Z"
}
```

The source field identifies whether AI-assisted (`ai`) or fallback (`fallback`) scheduling was used. Saved plan retrieval requires authentication and ownership; a plan belonging to another account is not returned.

### Stop the Application

```bash
docker compose down
```

PostgreSQL data persists in a Docker volume.

## Testing

As of December 3, 2026, the project has 127 passing automated tests: 115 backend tests and 12 frontend calendar tests.

From the `backend` directory, run:

```bash
python -m pip install -r requirements.txt
```

The backend currently has 115 automated tests covering:

- API health checks
- Input validation
- Task creation and retrieval
- Task editing and deletion
- Task priority validation
- Task difficulty validation
- Estimated study hours validation
- Default task attributes
- User registration and login
- Duplicate account prevention
- Unauthorized access
- Invalid JWT tokens
- Account isolation
- Prevention of unauthorized task modifications
- Prevention of unauthorized task deletion
- Handling of nonexistent tasks
- Persistence of task updates
- AI-assisted study plan generation
- Fallback scheduling
- Invalid study-time availability
- Study plan generation without tasks
- Study plan account isolation
- Availability period validation, chronological ordering, and overlap prevention
- Scheduling within dated time windows and estimated workloads
- Task attribute use in scheduling
- Automatic plan storage, retrieval, history ordering, and access control
- Preservation of availability and generation metadata
- Invalid calendar dates, leap-year dates, whitespace-only fields, and nonfinite study hours
- Deadline enforcement before, on, and after due dates in AI and fallback modes
- Malformed AI responses, incomplete generation, invalid task identifiers, connection failures, and timeouts

The study planner endpoint tests use simulated AI responses so they can run locally and through GitHub Actions without requiring Ollama.

Manual testing results for Milestone 4 are documented in `docs/milestone-4/manual-tests.md`.

### Run All Backend Checks

From the project root, run this command in PowerShell:

```powershell
.\run-tests.ps1
```

This runs:

- 115 automated tests using Pytest
- Code quality checks using Ruff
- Type checking using Mypy

Alternatively, from the `backend` directory, run:

```bash
python -m pytest -q
python -m ruff check .
python -m mypy --explicit-package-bases app
```

The explicit package bases option resolves module discovery for the current package structure.

### Latest Backend Test Results

December 3, 2026

| Check | Result |
|-------|--------|
| Pytest | 115 passed |
| Ruff | All checks passed |
| Mypy | No issues found in 9 source files |
| Test execution time | 21.36 seconds |

One nonblocking warning was reported in the latest run. Earlier runs reported a Starlette TestClient/httpx deprecation warning.

All checks should pass before merging changes. The backend workflow runs automated tests on GitHub. A separate frontend workflow has been added to run npm ci, tests, linting, and the production build using Node.js 24 on pushes and pull requests targeting main. Its first GitHub run is pending.

### Frontend Testing

Node.js and npm are required to run the frontend build locally.

From the frontend directory, run:

```bash
npm ci
npm test
npm run lint
npm run build
npm audit
```

The 12 calendar component tests use Vitest, React Testing Library, and jsdom. They cover current month display, today highlighting, task placement, priority classes, selected-date details, empty dates, month navigation, year transitions, returning to today, task edits, task deletion, and empty task lists.

Run `npm run test:watch` for interactive test development.

### Latest Frontend Test Results

December 3, 2026

| Check | Result |
|-------|--------|
| TypeScript compilation | Passed |
| Vite production build | Passed (432 ms) |
| Vitest | 12 passed (7.03 seconds total) |
| ESLint | Passed |
| npm security audit | 0 reported vulnerabilities |
| Task form styling | Verified |
| Docker application startup | Passed |
| Calendar desktop layout | Verified |
| Calendar mobile layout (iPhone 16 emulation, 393 px) | Verified visually |

Ten dependency vulnerabilities were initially identified during the npm security audit. The dependencies were updated using `npm audit fix`, and the production build was tested again successfully.

### Manual Task Management Testing

The task management functionality was tested through Swagger UI and the React dashboard.

Verified functionality includes:

- Creating academic tasks
- Retrieving saved tasks
- Editing existing tasks
- Updating task priority and difficulty
- Updating estimated study hours
- Displaying updated task information
- Deleting tasks
- Confirming task deletion
- Canceling task deletion
- Displaying styled dropdown menus and input fields

### Manual Academic Calendar Testing

On December 3, 2026, three tasks were created with different due dates and priority levels. The calendar displayed the correct dates and colors. Month navigation, year transitions, date selection, empty-date messages, and the Today button were checked. Editing a task moved it to its updated date and changed its priority color. Deleting a task removed it from the calendar. The updated tasks remained correct after refreshing and logging in again.

Mobile emulation revealed horizontal clipping. Responsive dashboard and calendar CSS was adjusted, and the calendar was visually checked again at a 393-pixel viewport. All seven columns and navigation controls fit in the viewport after the adjustment. Other mobile screen sizes have not been exhaustively tested.

### Manual AI Integration Testing

The AI study planner was tested through Swagger UI and the React dashboard.

Verified functionality includes:

- Successful local AI task prioritization
- Generation of a 90-minute study schedule
- Automatic fallback scheduling
- Display of AI-generated schedules on the frontend
- Identification of the scheduling source

On December 3, a direct structured-output test from the Docker backend returned [1, 2, 3] in 1.58 seconds. The live dashboard initially used fallback scheduling; AI-assisted generation succeeded after warming up and retrying the model. This direct timing does not measure full application latency.

Performance may vary depending on hardware, model loading time, and the number of academic tasks.

### Manual Availability and Persistence Testing

On December 1, 2026, the React dashboard generated a 150-minute schedule for three academic tasks across two dated availability periods. Both AI-assisted and fallback plans were generated and appeared in saved plan history. The tasks and saved plans remained available after restarting the Docker services and logging in again. The frontend production build passed, and all three Docker services started successfully.

On December 3, the rebuilt application retained existing tasks and saved plans. A live fallback test supplied 180 minutes across December 5 and December 9, with task deadlines on December 6–8. The application scheduled 120 minutes on December 5, left 60 minutes unused, and saved the plan. No sessions appeared after the deadlines. AI-assisted generation also succeeded on retry.

## Project Structure

- `frontend/` - React and TypeScript application
- `frontend/src/App.tsx` - Main application interface
- `frontend/src/App.css` - Dashboard and responsive styling
- `frontend/src/AcademicCalendar.tsx` - Monthly academic calendar component
- `frontend/src/AcademicCalendar.css` - Calendar styling
- `frontend/src/AcademicCalendar.test.tsx` - Automated calendar component tests
- `frontend/.dockerignore` - Docker build exclusions
- `backend/app/` - FastAPI application, database models, authentication, and API routes
- `backend/app/models.py` - Database models
- `backend/app/tasks.py` - Task management endpoints
- `backend/app/auth.py` - Authentication endpoints
- `backend/app/security.py` - Password hashing and JWT handling
- `backend/app/study_planner.py` - Ollama integration and AI response validation
- `backend/app/study_plans.py` - Study schedule generation and saved plan endpoints
- `backend/app/availability.py` - Availability period validation
- `backend/tests/` - Automated backend tests
- `docs/` - Requirements, architecture, and milestone documentation
- `compose.yaml` - Docker Compose configuration
- `.env.example` - Environment variable template
- `run-tests.ps1` - Backend testing and code quality checks
- `.github/workflows/backend-tests.yml` - Backend continuous integration
- `.github/workflows/frontend-tests.yml` - Frontend continuous integration
- `backend/tests/test_deadline_scheduling.py` - Deadline regression tests
- `backend/tests/test_study_planner.py` - AI response and failure tests
- `backend/tests/test_task_validation_extended.py` - Extended task validation tests

## Current Limitations

- The academic calendar displays task deadlines, not generated study sessions.
- Mobile layout verification is limited to the tested viewport.
- Frontend CI is configured but its first GitHub run has not yet been verified.
- Study sessions use a maximum duration of 30 minutes.
- Deadline enforcement applies to dated availability periods; the legacy minutes-only request has no calendar dates. Round-robin allocation may leave some urgent workloads incomplete.
- Availability periods cannot span midnight; separate periods are required.
- Historical plans are not automatically updated when tasks change.
- AI performance depends on local hardware and model availability.
- Larger task lists require additional AI performance testing.
- AI response validation is covered by dedicated automated tests, but live model output and latency can vary.
- The end-to-end study plan response time requirement requires further verification.
- Due dates are stored as strings and validated on task input. Legacy records with invalid dates or other invalid attributes may need correction.
- Authentication tokens expire after 60 minutes.
- Refreshing the frontend requires the user to log in again.
- Tasks created before authentication was implemented are not automatically assigned to user accounts.
- Existing databases require a manual schema update.
- Separate course management and study progress tracking are future enhancements.