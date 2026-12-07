# Python API Automation & Reliability Testing Framework

A hands-on Python project focused on API automation, backend testing, database validation, and test reliability using **FastAPI, pytest, HTTPX, SQLite, Pydantic, and uv**.

The project is being developed incrementally to build practical SDET skills and eventually evolve into an **AI Agent Reliability Testing Platform**.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| uv | Python package and environment management |
| FastAPI | Backend API development |
| pytest | Test automation framework |
| HTTPX | HTTP requests and API testing |
| FastAPI TestClient | Testing FastAPI endpoints without starting a separate server |
| SQLite | Database storage and validation |
| Pydantic | Request validation and response schemas |

## Project Structure

```text
api_automation/
│
├── app/
│   ├── __init__.py
│   └── main.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_users.py
│
├── pyproject.toml
├── uv.lock
└── README.md
```

## Features Implemented

### 1. FastAPI Application

- Created a FastAPI application.
- Implemented user creation using `POST /users`.
- Implemented user retrieval using `GET /users/{user_id}`.
- Added appropriate HTTP status codes.
- Implemented HTTP 404 responses for users that do not exist.
- Used FastAPI dependency injection with `Depends()`.

### 2. SQLite Database Integration

- Created reusable SQLite database connections.
- Created the users table.
- Implemented INSERT and SELECT queries.
- Used parameterized SQL queries to avoid unsafe query construction.
- Used `sqlite3.Row` to access database records using column names.
- Used `lastrowid` to retrieve automatically generated user IDs.
- Implemented database connection cleanup using `try/finally`.

### 3. API Automation with pytest

- Tested API response status codes.
- Validated JSON response data.
- Tested successful user creation.
- Tested user retrieval.
- Tested missing-user scenarios.
- Used pytest fixtures for reusable test setup.
- Verified API operations against actual database records.

### 4. Database Test Isolation

Implemented function-scoped fixtures using:

- `tmp_path` for temporary database files.
- `monkeypatch` to redirect the application to the test database.
- `yield` for fixture setup and teardown.
- `TestClient` as a context manager.

Each test receives an independent temporary database, preventing test data from leaking between tests.

### 5. Pydantic Request Validation

Implemented separate request and response models.

**Request model (`UserCreate`):**

- Validates incoming user data.
- Uses strict validation to prevent unwanted type coercion.
- Uses `EmailStr` to validate email formats.
- Uses `Field(min_length=1)` to reject empty names.
- Uses `extra="forbid"` to reject unexpected request fields.

**Response model (`UserResponse`):**

- Defines the expected API response structure.
- Validates outgoing response data.
- Filters out fields that are not part of the response contract.
- Helps prevent accidental exposure of sensitive information.

### 6. Negative API Testing

Implemented validation tests for:

- Missing email.
- Invalid email format.
- Invalid name data type.
- Empty name.
- Unexpected additional request fields.

Verified that invalid requests return HTTP 422 and do not insert records into the database.

### 7. API Response Schema Testing

- Validated successful response status codes.
- Checked required response fields.
- Verified response data types.
- Checked exact response field structure.
- Verified that sensitive fields such as passwords are not exposed.

### 8. Mock API Testing

Previously explored HTTPX `MockTransport` for testing API client behaviour without depending on an external API.

Implemented mock scenarios for:

- Successful GET requests.
- HTTP 404 responses.
- Successful POST requests.
- Successful DELETE requests.
- Parameterized API tests.

## Setup Instructions

### Prerequisites

- Python installed.
- uv installed.

Install uv if required:

```bash
pip install uv
```

### Clone the repository

```bash
git clone <your-repository-url>
cd api_automation
```

### Create a virtual environment

```bash
uv venv
```

### Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

If dependencies are declared in `pyproject.toml` and locked in `uv.lock`:

```bash
uv sync
```

Otherwise, add the required packages:

```bash
uv add fastapi httpx pytest email-validator
uv add --dev pytest-repeat
```

## Running the Application

Start the FastAPI application using Uvicorn:

```bash
uv run uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the complete test suite:

```bash
uv run pytest -v
```

Run a particular test file:

```bash
uv run pytest tests/test_users.py -v
```

Run tests with detailed output:

```bash
uv run pytest -v -s
```

Repeat tests five times:

```bash
uv run pytest --count=5 -v
```

The repeat command requires the `pytest-repeat` package.

## Current API Endpoints

| Method | Endpoint | Expected behaviour |
|---|---|---|
| POST | `/users` | Creates a user and returns HTTP 201 |
| GET | `/users/{user_id}` | Returns user details with HTTP 200 |
| GET | `/users/{user_id}` | Returns HTTP 404 if the user doesn't exist |

## Learning Concepts Covered

- Python decorators and retry logic.
- Object-oriented programming and inheritance.
- HTTPX Client and connection management.
- HTTP status codes and exception handling.
- pytest fixtures and fixture scopes.
- pytest parametrization.
- Mock API testing.
- SQL fundamentals and JOINs.
- SQLite integration.
- Database helper classes.
- FastAPI endpoint development.
- TestClient.
- Database isolation and flaky test prevention.
- Pydantic request and response models.
- HTTP 422 validation testing.
- FastAPI dependency injection.
- Database connection lifecycle management.
- API response schema testing.

## Upcoming Improvements

### API Testing and Framework Improvements

- API authentication and authorization testing.
- Advanced pytest fixtures and parametrization.
- API contract and schema testing.
- Improved test reporting and logging.
- More robust database fixture architecture.
- Test coverage and reliability improvements.

### Engineering and CI/CD

- Git and GitHub workflow improvements.
- Docker integration.
- CI/CD pipeline integration.
- Automated test execution in CI.
- Environment and configuration management.

### AI Reliability Engineering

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

## Project Goal

The long-term objective is to develop a practical **AI Agent Reliability Testing Platform**.

The project will combine traditional API automation, backend validation, database testing, and AI evaluation techniques.

Development will focus on understanding the implementation, writing meaningful tests, improving reliability, and building practical skills relevant to Python SDET and AI Reliability Engineering roles.

---

**Status:** Active learning and development in progress.

**Current milestone:** FastAPI application, SQLite integration, pytest database isolation, Pydantic validation, and API response testing.