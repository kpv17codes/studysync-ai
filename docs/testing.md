# Testing and Quality Assurance

## 1. Testing Strategy

StudySync AI uses automated backend tests, frontend component tests,
manual functional testing, production smoke tests, dependency security
audits, and user acceptance testing.

## 2. Automated Testing Results

| Metric | Result |
|---|---|
| Backend tests | 128 passed |
| Frontend tests | 12 passed |
| Total automated tests | 140 passed |
| Failed tests | 0 |
| Test pass rate | 100% |
| Backend combined coverage | 92% |
| Backend branch coverage | 82.41% |
| Covered branches | 89 of 108 |
| Backend linting | Pass |
| Backend type checking | Pass |
| Frontend linting | Pass |
| Frontend production build | Pass |

## 3. Backend Branch Coverage

| Module | Branch Coverage |
|---|---|
| auth.py | 75.00% |
| availability.py | 100.00% |
| database.py | 37.50% |
| main.py | 50.00% |
| security.py | 50.00% |
| study_planner.py | 78.12% |
| study_plans.py | 94.44% |
| tasks.py | 90.00% |
| Overall | 82.41% |

The overall backend branch coverage exceeds the required 70% threshold.
However, the database, main, and security modules require additional
branch coverage.

## 4. Manual Functional Testing

### Milestone 4

| Test Scenario | Result |
|---|---|
| Application launch | Pass |
| Task creation | Pass |
| Database persistence | Pass |
| Invalid task title | Pass |
| Missing required field | Pass |
| Backend availability | Pass |

### Milestone 6 Production Testing

| Test Scenario | Result |
|---|---|
| User login | Pass |
| User logout | Pass |
| Task creation | Pass |
| Task editing | Pass |
| Task deletion | Pass |
| Task persistence after logging in again | Pass |
| AI study plan generation | Pass |
| Multiple availability periods | Pass |
| Study plan persistence | Pass |
| Schedule within available time | Pass |
| Session persistence after page refresh | Issue identified |

## 5. Security Testing

Python dependencies were audited using pip-audit.
Frontend dependencies were audited using npm audit.

The initial Python audit identified a vulnerable version of
opentelemetry-api. The dependency was updated from version 1.45.1
to 1.45.2 to address CVE-2026-126360.

All 128 backend tests passed following the dependency update.

| Security Check | Result |
|---|---|
| Frontend dependency vulnerabilities | 0 found |
| Local Python environment vulnerabilities | 0 found |
| Invalid credentials rejection | Pass |
| Unauthorized access rejection | Pass |
| Invalid token rejection | Pass |
| Task account isolation | Pass |
| Study plan account isolation | Pass |
| Backend regression testing | Pass |

## 6. AI Feature Testing

A focused suite of 73 AI and scheduling-related automated tests
passed in 5.93 seconds.

Testing included:

- AI response validation
- AI connection failures and timeouts
- Deterministic fallback scheduling
- Deadline constraints
- Availability validation
- Task workload constraints
- Study plan persistence

Live production testing confirmed that the AI study planner
generated and saved a schedule within the available study time.

One limitation was identified: the scheduler may distribute time
equally among tasks even when an urgent task requires more time.

Additional evaluation details are available in ai-feature.md.

## 7. Continuous Integration and Deployment

GitHub Actions successfully executed backend and frontend checks.
Production deployment and smoke testing were also completed
successfully on Render.

## 8. User Acceptance Testing

Three external users were invited to evaluate the deployed
application.

The evaluation includes registration, login, task management,
AI study plan generation, and general usability.

Individual feedback and results are pending.

## 9. Performance and Accessibility Testing

### Performance Results

Production API response times were measured using Chrome
Developer Tools on December 6, 2026.

| Operation | Response Time | HTTP Status |
|---|---|---|
| User login | 1.67 seconds | 200 |
| Retrieve academic tasks | 75 ms | 200 |
| Retrieve saved study plans | 72 ms | 200 |
| AI study plan generation | 654 ms | 200 |

AI study plan generation met the 10-second response-time
requirement in the tested scenario.

Full dashboard rendering times and performance with 100
academic tasks were not verified.

### Additional Functional Testing

| Requirement | Result |
|---|---|
| FR-307 - Overdue task indicator | Partial |
| FR-402 - Update availability | Pass |
| FR-403 - Remove availability | Pass |
| FR-503 - Calendar date selection | Pass |
| FR-504 - Calendar synchronization | Pass |

### Accessibility Results

| Test | Result |
|---|---|
| Lighthouse accessibility score | 91/100 |
| Color contrast | Failed |
| Basic keyboard navigation | Pass |
| Visible keyboard focus | Pass |
| Tablet layout at 768px | No document-level overflow |
| Small mobile layout | Content clipping observed |

The Lighthouse audit reported an HTTP 503 warning and
evaluated the login screen. Therefore, the accessibility
score is preliminary and does not establish full WCAG AA
compliance.

Improving color contrast and mobile responsiveness is
recommended for future development.

## 10. Known Issues and Testing Limitations

- Unexpected logout after refreshing the application.
- Unequal task workloads may receive equal study time.
- Some backend modules remain below 70% branch coverage.
- Frontend code coverage has not been measured.
- Automated browser-based end-to-end testing has not been verified.
- External user acceptance testing results are pending.
- Final backend requirements audit confirmation is pending.
