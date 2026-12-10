# PyTestForge — Python API Automation & Reliability Testing Framework

A hands-on Python project focused on API automation, backend testing, database validation, test reliability, and containerization using **Python, FastAPI, pytest, HTTPX, SQLite, Pydantic, uv, Uvicorn, Docker, and GitHub Actions**.

This project is being developed incrementally to build practical Software Development Engineer in Test (SDET) skills and eventually evolve into an **AI Agent Reliability Testing Platform**.

The project emphasizes practical test engineering: writing meaningful automated tests, validating backend behaviour, maintaining test isolation, containerizing applications, and integrating automated test execution into a CI/CD pipeline.

---

## Live Test Report

The project is configured to publish its latest successful test report through GitHub Pages.

**Report URL:**  
[PyTestForge — Live HTML Test Report](https://mhaque2000.github.io/PyTestForge/)

Reports are generated automatically through GitHub Actions and deployed after successful test runs triggered by pushes to the `main` branch.

The standalone HTML report provides:

- Individual test results and execution durations.
- Passed, failed, and skipped test information.
- Test execution details and failure information.

GitHub Actions also uploads the HTML report as a workflow artifact with a retention period of 14 days.

> **Deployment status:** GitHub Pages deployment is configured. The live report becomes available after a successful deployment to `main`.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| uv | Python package and environment management |
| FastAPI | Backend API development |
| Uvicorn | ASGI server for running FastAPI |
| pytest | Test automation framework |
| HTTPX | HTTP client and request handling |
| FastAPI TestClient | In-process API testing |
| SQLite | Database storage and validation |
| Pydantic | Request validation and response schemas |
| pytest-html | HTML test execution reports |
| pytest-repeat | Repeated test execution |
| Git and GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration and automated test execution |
| GitHub Pages | Hosting HTML test reports |
| Docker | Application containerization |
| Docker Compose | Multi-container application configuration |

---

## Project Structure

```text
PyTestForge/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── src/
│   └── fastapi_sqlite_integration_testing/
│       ├── __init__.py
│       │
│       ├── app/
│       │   ├── __init__.py
│       │   └── main.py
│       │
│       └── test/
│           ├── __init__.py
│           ├── conftest.py
│           ├── test_users.py
│           ├── test_docker_api.py
│           │
│           └── test_data/
│               ├── __init__.py
│               └── user_payloads.py
│
├── STUDY_NOTES/
│   ├── PYTHON_ADVANCED_NOTES.md
│   ├── PYTEST_NOTES.md
│   ├── SQL_NOTES.md
│   ├── DOCKER_NOTES.md
│   └── GITHUB_ACTIONS_NOTES.md
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
└── README.md
```

*Note: The study-notes filenames shown above represent the intended documentation organization. Keep only the files that actually exist in your repository.*

---

# Features Implemented

## 1. FastAPI Application

- Created a FastAPI application.
- Implemented user creation using `POST /users`.
- Implemented user retrieval using `GET /users/{user_id}`.
- Implemented user deletion using `DELETE /users/{user_id}`.
- Added appropriate HTTP status codes.
- Implemented HTTP 404 responses for users that do not exist.
- Implemented HTTP 409 responses for duplicate email addresses.
- Used FastAPI dependency injection with `Depends()`.

## 2. SQLite Database Integration

- Created reusable SQLite database connections.
- Created the users table with appropriate constraints.
- Implemented INSERT, SELECT, and DELETE queries.
- Used parameterized SQL queries to prevent unsafe query construction.
- Used `sqlite3.Row` to access database records using column names.
- Used `lastrowid` to retrieve automatically generated user IDs.
- Implemented database connection cleanup using `try/finally`.
- Added a UNIQUE constraint to prevent duplicate email addresses.
- Implemented transaction rollback when database integrity errors occur.
- Configured the database path using the `DB_PATH` environment variable.
- Added automatic creation of the database directory when required.

## 3. API Automation with pytest

- Tested API response status codes.
- Validated JSON response data.
- Tested successful user creation.
- Tested user retrieval.
- Tested user deletion.
- Tested missing-user scenarios.
- Used pytest fixtures for reusable test setup.
- Verified API operations against actual SQLite database records.
- Used `pytest.raises()` to verify expected database exceptions.

## 4. Database Test Isolation

Implemented function-scoped fixtures using:

- `tmp_path` to create unique temporary database directories.
- `monkeypatch` to redirect the application to a temporary test database.
- `yield` for fixture setup and teardown.
- `TestClient` as a context manager.
- FastAPI `dependency_overrides` to inject test database connections.

Each test receives an independent temporary database.

This prevents shared database state, test data leakage, and unexpected dependencies between test cases.

## 5. Pydantic Request Validation

Implemented separate request and response models.

**Request model (`UserCreate`):**

- Validates incoming user data.
- Uses strict validation to prevent unwanted type coercion.
- Uses `EmailStr` to validate email formats.
- Uses `Field(min_length=1, max_length=100)` to enforce name length.
- Uses `extra="forbid"` to reject unexpected request fields.
- Uses a custom `field_validator` to trim whitespace and reject whitespace-only names.

**Response model (`UserResponse`):**

- Defines the expected API response structure.
- Validates outgoing response data.
- Restricts the response to declared fields.
- Helps prevent accidental exposure of undeclared response fields.

## 6. Negative API Testing

Implemented validation tests for:

- Missing email.
- Invalid email format.
- Invalid name data type.
- Empty name.
- Whitespace-only name.
- Unexpected additional request fields.

Verified that invalid requests return HTTP 422 and do not insert records into the database.

## 7. API Response Schema Testing

- Validated successful response status codes.
- Checked required response fields.
- Verified response data types.
- Checked the exact response field structure.
- Validated JSON content type.
- Verified that sensitive fields such as passwords are not exposed.

## 8. Parametrized API Validation Testing

Used `pytest.mark.parametrize` to execute multiple validation scenarios through a reusable test function.

Externalized test payloads into:

`test_data/user_payloads.py`

Implemented readable test IDs using the `ids` argument.

Validated:

- Expected HTTP status codes.
- Expected validation fields using the `loc` attribute.
- Expected validation categories using the `type` attribute.
- JSON response structure.
- Database state after invalid requests.

This improves test maintainability and makes failures easier to identify.

## 9. Duplicate Email and Database Constraint Testing

Implemented database-level and API-level duplicate email tests.

**Database-level testing:**

- Verified that SQLite rejects duplicate email addresses.
- Used `pytest.raises(sqlite3.IntegrityError)`.
- Verified that failed insertions do not create additional records.

**API-level testing:**

- Verified successful creation of the first user.
- Attempted to create another user with the same email.
- Verified HTTP 409 Conflict.
- Validated the error response.
- Verified that only one database record exists.

## 10. Mock API Testing

Explored HTTPX `MockTransport` for testing API client behaviour without depending on an external API.

Explored mock scenarios for:

- Successful GET requests.
- HTTP 404 responses.
- Successful POST requests.
- Successful DELETE requests.
- Parameterized API tests.

This was a separate learning exercise and is not currently part of the FastAPI TestClient integration suite.

## 11. Pytest Markers and Test Selection

Implemented custom pytest markers to categorize tests and control test execution.

Markers currently used:

- `smoke`: Critical application functionality.
- `regression`: Tests that verify existing functionality.
- `integration`: Tests involving multiple application components.
- `slow`: Registered for future use.

Configured custom markers in `pyproject.toml` to avoid unknown-marker warnings.

Used pytest selection options:

- `-m` to select tests by marker.
- `-k` to select tests by matching test names or expressions.

Example commands:

```bash
uv run pytest -v -m smoke
uv run pytest -v -m "smoke or regression"
uv run pytest -v -m integration
uv run pytest -v
```

## 12. HTML Test Reporting

Integrated `pytest-html` to generate standalone HTML test execution reports.

Implemented report generation using:

```bash
uv run pytest -v --html=reports/report.html --self-contained-html
```

The report provides:

- Passed, failed, and skipped test results.
- Test execution details.
- Failure information and assertion details.
- A shareable record of test execution.

Verified both successful and failed test reporting using a temporary demonstration failure test, which was subsequently removed.

## 13. Git and GitHub Workflow

Used Git and GitHub to manage project development.

Practised:

- Checking repository status.
- Reviewing commit history.
- Configuring remote repositories.
- Creating feature branches.
- Committing changes with descriptive messages.
- Pushing feature branches to GitHub.
- Creating pull requests.
- Reviewing automated checks before merging.

The CI/CD implementation was developed on a separate feature branch:

`feature/add-github-actions`

## 14. GitHub Actions Continuous Integration

Configured a GitHub Actions workflow in:

`.github/workflows/tests.yml`

The workflow is designed to run automated tests on:

- Pushes to `main`.
- Pushes to feature branches matching `feature/**`.
- Pull requests targeting `main`.

The CI pipeline performs the following steps:

1. Checks out the repository.
2. Installs uv.
3. Sets up Python 3.14.
4. Installs dependencies using the committed lockfile.
5. Checks Docker availability.
6. Builds the FastAPI Docker image.
7. Starts the API container.
8. Waits for API readiness.
9. Executes the complete pytest suite.
10. Stops and removes the API container.
11. Generates and uploads the HTML test report.

Dependency installation uses:

```bash
uv sync --python 3.14 --locked --dev
```

Test execution uses:

```bash
uv run --locked pytest -v --html=reports/report.html --self-contained-html
```

The HTML report is uploaded using `actions/upload-artifact@v4` with a 14-day retention period.

The upload step uses `if: always()` so that GitHub Actions attempts to preserve the report even if the test step fails.

## 15. Docker Integration Testing in CI

Implemented Docker-based API integration testing as part of the GitHub Actions pipeline.

The Docker integration tests use HTTPX to communicate with the FastAPI application running inside a real Docker container.

The test module is:

`src/fastapi_sqlite_integration_testing/test/test_docker_api.py`

The tests cover:

- Verifying that the Docker-hosted API is reachable.
- Verifying HTTP 404 responses for missing users.
- Creating a user and retrieving the created user.
- Cleaning up created test data using `try/finally`.

The Docker API test client uses:

```python
BASE_URL = "http://localhost:8000"
```

This is appropriate because the API container publishes its port to the GitHub Actions runner.

The CI pipeline starts the API container before running the tests and removes it after test execution.

### Latest verified GitHub Actions result

| Metric | Result |
|---|---:|
| Total tests | 33 |
| Passed | 33 |
| Failed | 0 |
| Docker integration tests | 3 passed |

The three Docker integration tests are:

```text
test_docker_api_is_running
test_docker_api_returns_404_for_missing_user
test_docker_create_and_get_user
```

The latest inspected GitHub Actions run completed successfully.

## 16. GitHub Pages Test Report Deployment

Configured a second GitHub Actions job to publish the HTML test report using GitHub Pages.

The deployment job:

- Runs after the test job succeeds.
- Publishes only after a push to `main`.
- Downloads the HTML report artifact.
- Renames `report.html` to `index.html`.
- Uploads the website artifact.
- Deploys the report using GitHub Pages.

The deployment uses:

- `actions/configure-pages@v5`
- `actions/upload-pages-artifact@v4`
- `actions/deploy-pages@v4`

This provides a browser-accessible test report instead of requiring team members to download the HTML artifact manually.

**Deployment condition:** A successful test run following a push to `main`.

## 17. Docker Application Containerization

Introduced Docker to package and run the FastAPI application in an isolated container environment.

Implemented:

- Installed and configured Docker Desktop with the WSL 2 backend on Windows.
- Verified the Docker installation using the `hello-world` image.
- Created a Dockerfile using the official `python:3.14-slim` base image.
- Installed uv inside the image.
- Copied project dependency configuration and application source code.
- Installed locked production dependencies using `uv sync --locked --no-dev`.
- Configured the application working directory.
- Exposed port 8000.
- Configured Uvicorn to bind to `0.0.0.0` inside the container.
- Built the application image as `pytestforge`.
- Started the application using a Docker container.
- Accessed FastAPI Swagger documentation through the mapped host port.

**Docker image build:**

```bash
docker build -t pytestforge .
```

**Start the container:**

```bash
docker run -d --name pytestforge-api -p 8000:8000 pytestforge
```

**Check running containers:**

```bash
docker ps
```

**View application logs:**

```bash
docker logs --tail 100 pytestforge-api
```

**Stop the container:**

```bash
docker stop pytestforge-api
```

**Remove the container:**

```bash
docker rm pytestforge-api
```

Application URL:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

## 18. Docker Configuration and Application Startup

Created a `.dockerignore` file to exclude unnecessary files from the Docker build context.

Excluded items include:

- `.venv/`
- `.git/`
- `.github/`
- Python cache files.
- Test reports.
- Local environment files.
- Local SQLite database files.

Configured FastAPI application initialization using its lifespan mechanism.

Implemented database table creation during application startup using:

- `asynccontextmanager`
- FastAPI lifespan
- The existing `create_table()` function

This ensures the application initializes its database schema when running independently of pytest.

This also addresses an important difference between test environments and actual application execution: pytest fixtures initialize test databases, but Docker containers do not execute pytest fixtures when starting the application.

## 19. Docker Volumes and Database Persistence

Implemented and verified persistent SQLite storage using a named Docker volume.

The application supports configuring its database path through the `DB_PATH` environment variable.

The application creates the database directory when required.

Example:

```powershell
docker volume create pytestforge-data

docker run -d `
  --name pytestforge-api `
  -p 8000:8000 `
  -e DB_PATH=/app/data/user.db `
  -v pytestforge-data:/app/data `
  pytestforge
```

Verified that database records remain available after:

1. Creating a user through the API.
2. Stopping and removing the container.
3. Creating a new container with the same named volume.
4. Retrieving the previously created user.

This demonstrates that Docker volumes can preserve database data independently of the container lifecycle.

## 20. Docker Compose

Introduced Docker Compose to manage the FastAPI application container and its configuration.

The current `compose.yaml` configuration includes:

- FastAPI API service.
- Docker image build configuration.
- Container name.
- Port mapping.
- Database path environment configuration.
- Named volume configuration.
- Container restart policy.
- Reuse of the existing external Docker volume.

The current configuration uses an external named volume:

```yaml
volumes:
  pytestforge-data:
    external: true
    name: pytestforge-data
```

The external volume is managed independently of the Compose project.

This means Compose reuses the existing volume instead of creating and managing it.

Practised the following Docker Compose concepts:

- Service configuration.
- Named volumes.
- External volumes.
- Container lifecycle management.
- Application configuration through environment variables.
- Persistence across container recreation.
- `docker compose up` and `docker compose down`.

A separate Compose-based pytest service is the next planned improvement.

---

# Setup Instructions

## Prerequisites

- Python 3.14 or a compatible project-supported Python version.
- uv installed.
- Docker Desktop (required only for Docker execution).

Install uv if required:

```bash
pip install uv
```

## Clone the repository

```bash
git clone https://github.com/Mhaque2000/PyTestForge.git
cd PyTestForge
```

## Create a virtual environment

```bash
uv venv
```

## Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

## Install dependencies

Install dependencies declared in `pyproject.toml` and synchronized with `uv.lock`:

```bash
uv sync --locked --dev
```

If additional dependencies are required in the future, add them through uv:

```bash
uv add fastapi httpx pytest email-validator uvicorn
uv add --dev pytest-repeat pytest-html
```

## Verify the lockfile

```bash
uv lock --check
```

---

# Running the Application Locally

Start the FastAPI application using Uvicorn:

```bash
uv run uvicorn fastapi_sqlite_integration_testing.app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

---

# Running the Application with Docker

Make sure Docker Desktop is running before executing Docker commands.

## Build the Docker image

From the project root directory:

```bash
docker build -t pytestforge .
```

## Start a container

```bash
docker run -d --name pytestforge-api -p 8000:8000 pytestforge
```

## Verify the running container

```bash
docker ps
```

## View container logs

```bash
docker logs pytestforge-api
```

## Access the application

Application:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

## Stop and remove the container

```bash
docker stop pytestforge-api
docker rm pytestforge-api
```

---

# Running the Application with Persistent Docker Storage

Create the named volume:

```bash
docker volume create pytestforge-data
```

Start the application with persistent database storage:

```powershell
docker run -d `
  --name pytestforge-api `
  -p 8000:8000 `
  -e DB_PATH=/app/data/user.db `
  -v pytestforge-data:/app/data `
  pytestforge
```

Verify the container:

```bash
docker ps
```

Stop and remove the container:

```bash
docker stop pytestforge-api
docker rm pytestforge-api
```

The named volume remains available for a future container using the same volume.

---

# Running with Docker Compose

Make sure Docker Desktop is running.

Start the Compose services:

```bash
docker compose up -d --build
```

Check service status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Stop and remove the Compose containers and network:

```bash
docker compose down
```

**Important:** The current configuration uses an external named volume. Removing Compose containers does not remove this external volume.

To inspect available volumes:

```bash
docker volume ls
```

---

# Running Tests

Run the complete test suite:

```bash
uv run pytest -v
```

Run a particular test file:

```bash
uv run pytest src/fastapi_sqlite_integration_testing/test/test_users.py -v
```

Run Docker integration tests:

```bash
uv run pytest src/fastapi_sqlite_integration_testing/test/test_docker_api.py -v
```

**Note:** The Docker integration tests require the FastAPI application to be running and reachable at `http://localhost:8000`.

Run tests with detailed output:

```bash
uv run pytest -v -s
```

Repeat tests five times:

```bash
uv run pytest --count=5 -v
```

The repeat command requires the `pytest-repeat` package.

## Generate an HTML Report

```bash
uv run pytest -v --html=reports/report.html --self-contained-html
```

The report is generated at:

```text
reports/report.html
```

## Running Tests by Marker

Run smoke tests:

```bash
uv run pytest -v -m smoke
```

Run smoke and regression tests:

```bash
uv run pytest -v -m "smoke or regression"
```

Run integration tests:

```bash
uv run pytest -v -m integration
```

Exclude slow tests:

```bash
uv run pytest -v -m "not slow"
```

Select tests by name:

```bash
uv run pytest -v -k "test_create_user"
```

---

# Current API Endpoints

| Method | Endpoint | Expected behaviour |
|---|---|---|
| POST | `/users` | Creates a user and returns HTTP 201 |
| POST | `/users` | Returns HTTP 409 if the email already exists |
| POST | `/users` | Returns HTTP 422 if request validation fails |
| GET | `/users/{user_id}` | Returns user details with HTTP 200 |
| GET | `/users/{user_id}` | Returns HTTP 404 if the user does not exist |
| DELETE | `/users/{user_id}` | Deletes a user and returns HTTP 204 |
| DELETE | `/users/{user_id}` | Returns HTTP 404 if the user does not exist |

---

# Learning Concepts Covered

## Python

- Decorators and retry logic.
- Object-oriented programming and inheritance.
- Exception handling.
- Function arguments and keyword arguments.
- Introduction to asynchronous Python.
- FastAPI lifespan and application startup.

## API Automation

- HTTP methods and status codes.
- HTTPX Client and connection management.
- API response validation.
- Request and response schemas.
- Negative API testing.
- Parametrized API testing.
- Mock API testing.
- Docker-hosted API integration testing.

## pytest

- Fixtures and fixture scopes.
- Fixture setup and teardown using `yield`.
- `conftest.py`.
- Parametrization and readable test IDs.
- Exception testing using `pytest.raises()`.
- Test isolation and repeat execution.
- Custom markers.
- Test selection using `-m` and `-k`.
- HTML test reporting.
- API integration testing.

## SQL and Database Testing

- SQL fundamentals and JOINs.
- SQLite integration.
- Parameterized SQL queries.
- Database helper classes.
- Database constraints and transaction rollback.
- Database state validation.
- Duplicate data detection.
- Database persistence using Docker volumes.

## FastAPI and Backend Testing

- FastAPI endpoint development.
- TestClient.
- Pydantic request and response models.
- FastAPI dependency injection.
- Database connection lifecycle management.
- Temporary test databases.
- Dependency overrides.
- HTTP 409 and HTTP 422 validation testing.
- Application startup and shutdown using FastAPI lifespan.

## Git and CI/CD

- Git repository management.
- Feature branches and commits.
- Pull requests and merge workflow.
- GitHub Actions.
- Automated test execution.
- Locked dependency installation with uv.
- Docker image build and container startup in CI.
- API readiness checks.
- HTML report artifacts.
- GitHub Pages deployment configuration.

## Docker

- Docker images and containers.
- Dockerfile instructions.
- Docker build and run commands.
- Port mapping.
- Container logs and lifecycle.
- Docker build context and `.dockerignore`.
- Running FastAPI with Uvicorn inside a container.
- Application database initialization at startup.
- Docker volume persistence.
- Docker Compose services and configuration.
- External named volumes.
- Docker integration testing.

---

# Upcoming Improvements

## API Testing and Framework Improvements

- Authentication and authorization testing.
- More comprehensive API boundary-value testing.
- API contract and schema testing.
- Improved test logging.
- Better test data management.
- Database migration strategy.
- Test coverage and reliability improvements.

## Engineering and CI/CD

- Run pytest as a separate Docker Compose service.
- Add container health checks.
- Improve environment and configuration management.
- Improve reporting and test execution evidence.
- Configure branch protection and quality gates.
- Container image security and optimization.
- Improve CI test isolation and cleanup.

## Async Python and API Testing

- Understand Python coroutines and event loops.
- Learn `async` and `await`.
- Async API requests using HTTPX `AsyncClient`.
- Asynchronous API testing with pytest.
- Understand synchronous versus asynchronous database operations.

## AI Reliability Engineering

Progressively evolve the project into an **AI Agent Reliability Testing Platform** that can evaluate AI-powered applications for:

- Response correctness and consistency.
- API reliability and failure handling.
- Retry behaviour and timeout handling.
- Data consistency.
- LLM evaluation quality.
- Hallucination detection.
- Prompt and response validation.
- Agent execution reliability.
- Tool-calling accuracy.
- Agent security and failure recovery.

---

# Project Goal

The long-term objective is to develop a practical **AI Agent Reliability Testing Platform**.

The project will combine traditional API automation, backend validation, database testing, CI/CD engineering, containerization, and AI evaluation techniques.

Development will focus on understanding the implementation, writing meaningful tests, improving reliability, and building practical skills relevant to Python SDET and AI Reliability Engineering roles.

---

## Project Status

**Status:** Active learning and development in progress.

**Implemented milestones:**

- Python automation and advanced Python concepts.
- FastAPI application development.
- SQLite database integration and validation.
- pytest fixtures, parametrization, markers, and test isolation.
- Pydantic request and response validation.
- Positive and negative API testing.
- HTTPX API client and mock transport exercises.
- Git and GitHub feature branch workflow.
- GitHub Actions continuous integration.
- pytest HTML reporting.
- GitHub Pages report deployment configuration.
- Docker image creation and application containerization.
- Docker API integration testing.
- Docker volume persistence.
- Initial Docker Compose configuration.

**Latest verified CI result:** 33 passed, 0 failed.

**Docker CI status:** Docker image build, API container startup, readiness check, all three Docker integration tests, and container cleanup passed in the inspected GitHub Actions run.

**Current learning milestone:** Docker Compose and running automated API tests as a separate service.

**Long-term project goal:** Evolve PyTestForge into an AI Agent Reliability Testing Platform.