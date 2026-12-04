# Deployment Guide

## 1. Production Environment

StudySync AI is deployed using cloud services that provide public access without requiring users to install software locally.

**Live application:** https://studysync-ai-zac4.onrender.com

**GitHub repository:** https://github.com/kpv17codes/studysync-ai

| Component | Technology | Hosting |
|---|---|---|
| Frontend | React, TypeScript, Vite | Render |
| Backend | FastAPI, Python | Render |
| Database | PostgreSQL | Neon |
| Hosted AI | GPT-OSS 20B | Groq |
| Container registry | Docker images | GitHub Container Registry |
| CI/CD | GitHub Actions | GitHub |

The deployment uses free service plans.

## 2. Cloud Architecture

```mermaid
flowchart TD
    U[User Browser] -->|HTTPS| R[Render Web Service]

    subgraph Render
        R --> F[React Frontend]
        F -->|REST API| B[FastAPI Backend]
    end

    B -->|PostgreSQL Connection| N[Neon Database]
    B -->|HTTPS API| G[Groq AI Service]
    B --> H[Fallback Study Planner]

    GH[GitHub Repository] --> CI[GitHub Actions]
    CI --> CR[GitHub Container Registry]
    CR --> R
```

The production Docker image contains both the compiled frontend and the backend. FastAPI serves the frontend and exposes API endpoints under the `/api` prefix.

Neon provides persistent database storage independently of the Render container.

## 3. Continuous Integration and Deployment

The project uses GitHub Actions to automate testing, container builds, and production deployment.

```mermaid
flowchart TD
    A[Feature Branch] --> B[Pull Request]
    B --> C[Backend and Frontend Checks]
    C --> D{Checks Passed?}
    D -->|No| E[Fix Issues]
    E --> C
    D -->|Yes| F[Teammate Review]
    F --> G[Merge to Main]
    G --> H[Verify Main Branch Checks]
    H --> I[Build Production Docker Image]
    I --> J[Publish Image to GHCR]
    J --> K[Trigger Render Deployment]
    K --> L[Verify Deployed Commit]
    L --> M[Production Smoke Tests]
```

Backend checks include Ruff, Mypy, and Pytest. Frontend checks include automated tests, linting, and a production build.

The deployment workflow verifies that both CI workflows succeeded for the same commit before building and publishing the production image.

Images are tagged with both `latest` and the corresponding Git commit SHA.

## 4. Environment Variables

Production credentials are configured through Render and GitHub settings rather than stored in source code.

### Render

| Variable | Purpose |
|---|---|
| DATABASE_URL | Neon PostgreSQL connection |
| JWT_SECRET_KEY | Authentication token signing |
| AI_PROVIDER | Selects the hosted AI provider |
| GROQ_API_KEY | Authenticates Groq API requests |
| GROQ_MODEL | Selects the hosted AI model |

Production uses `groq` as the AI provider and `openai/gpt-oss-20b` as the model.

### GitHub Actions

| Configuration | Type | Purpose |
|---|---|---|
| RENDER_DEPLOY_HOOK | Secret | Triggers production deployment |
| PRODUCTION_URL | Repository variable | Identifies the live application |
| GITHUB_TOKEN | Built-in token | Authenticates registry and repository operations |

Actual credential values must not be committed to the repository.

## 5. Local Deployment

Prerequisites:

- Git
- Docker Desktop
- Docker Compose
- Ollama for local AI-assisted planning

Clone the repository:

```bash
git clone https://github.com/kpv17codes/studysync-ai.git
cd studysync-ai
```

Create a local `.env` file using `.env.example` as a reference and configure the required environment variables.

Start the local services:

```bash
docker compose up -d --build
```

Local application addresses:

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API documentation: http://localhost:8000/docs

For local AI functionality, install and start Ollama with the configured model:

```bash
ollama pull llama3.2:1b
```

If the AI service is unavailable, the application uses its deterministic fallback planner.

Stop the local services:

```bash
docker compose down
```

The PostgreSQL volume is retained unless explicitly removed.

## 6. Production Deployment

Production deployment is triggered automatically after changes are merged into `main` and the required CI checks succeed.

The deployment workflow:

1. Verifies successful backend and frontend checks.
2. Checks out the tested commit.
3. Builds the production Docker image.
4. Publishes the image to GitHub Container Registry.
5. Triggers Render using the deployment hook.
6. Verifies that the deployed version matches the expected commit.
7. Performs production smoke tests.

Deployment history and workflow logs are available through GitHub Actions and the Render dashboard.

## 7. Production Smoke Testing

The deployment workflow checks the following endpoints:

- `GET /api/health`
- `GET /`

The health endpoint returns the application status and deployed commit version.

The workflow confirms that the backend is responding, the expected version is deployed, and the frontend is accessible.

Additional manual production verification included:

- Accessing the application from a mobile device using cellular data.
- Account registration and authentication.
- Creating and retrieving tasks.
- Confirming cloud database persistence.
- Successfully generating an AI-assisted study plan.

## 8. Rollback Procedure

If a deployment introduces a regression:

1. Identify the last known working commit in GitHub.
2. Review the failed deployment and application logs.
3. Revert the problematic changes through a pull request.
4. Allow the CI checks to complete.
5. Merge the approved revert into `main`.
6. Confirm successful automatic deployment and smoke testing.
7. Manually verify the affected functionality.

Previously published commit-specific Docker images can also support manual recovery.

Database changes must be evaluated separately because reverting application code does not automatically reverse database changes.

## 9. Deployment Limitations

- Render's free service may experience cold-start delays after inactivity.
- Neon and Groq impose free-tier usage limits.
- Hosted AI requires an external service connection.
- The application uses fallback scheduling when AI generation fails.
- Production scalability under heavy workloads has not been established.
- Automated database schema migrations are not currently implemented.

## 10. Performance Testing

Performance testing was conducted using Locust against the local Docker environment.

Five concurrent users generated 132 completed requests over a 60-second test with zero failures. Study plan generation averaged 2.69 seconds, with a maximum observed response time of 8.19 seconds.

The tested workload satisfied the 10-second study plan generation requirement.

Detailed results and reproduction instructions are available in the [Performance Testing Report](../performance/README.md).