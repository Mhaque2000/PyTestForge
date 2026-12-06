# Python API Automation & Reliability Testing Framework

A hands-on Python project for learning and implementing API automation, backend testing, database validation, and test reliability using **FastAPI, pytest, HTTPX, SQLite, and uv**.

The goal is to build a maintainable API testing framework and progressively expand it into an AI Reliability Testing Platform.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Primary programming language |
| uv | Python package and environment management |
| FastAPI | Backend API development |
| pytest | Test automation framework |
| HTTPX | HTTP requests and API testing |
| FastAPI TestClient | Testing FastAPI endpoints without starting a server |
| SQLite | Database storage and validation |
| Pydantic | Request data validation |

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
- Added HTTP status code handling.
- Implemented HTTP 404 responses for users that do not exist.

### 2. SQLite Database Integration

- Created SQLite database connections.
- Created the users table.
- Implemented INSERT and SELECT queries.
- Used parameterized SQL queries to avoid unsafe query construction.
- Used `sqlite3.Row` to access database records using column names.
- Used `lastrowid` to retrieve automatically generated user IDs.
- Implemented database connection cleanup.

### 3. API Automation with pytest

- Tested API response status codes.
- Validated JSON response data.
- Tested successful user creation.
- Tested user retrieval.
- Tested missing-user scenarios.
- Used pytest fixtures for reusable test setup.

### 4. Database Test Isolation

Implemented function-scoped fixtures using:

- `tmp_path` for temporary database files.
- `monkeypatch` to redirect the application to the test database.
- `yield` for fixture setup and teardown.
- `TestClient` for testing the actual FastAPI application.

Each test receives an independent temporary database, preventing test data from leaking between tests.

### 5. Mock API Testing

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

If dependencies are already declared in `pyproject.toml` and locked in `uv.lock`:

```bash
uv sync
```

Otherwise, add the required packages:

```bash
uv add fastapi httpx pytest email-validator
uv add --dev pytest-repeat
```

Pydantic email validation is part of the current learning exercise.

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
| GET | `/users/{user_id}` | Returns user details |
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

## Upcoming Improvements

- Pydantic request validation.
- Negative API testing and HTTP 422 validation.
- Better database fixture architecture.
- API authentication and authorization testing.
- Advanced pytest fixtures and parametrization.
- API schema and contract testing.
- Docker and CI/CD integration.
- AI agent reliability and LLM evaluation testing.

## Project Goal

The long-term objective is to develop an **AI Agent Reliability Testing Platform** that can evaluate AI-powered applications for:

- Response correctness.
- API reliability.
- Failure handling.
- Retry behaviour.
- Data consistency.
- LLM evaluation quality.
- Agent execution reliability.

This project is being developed incrementally, with a focus on understanding the implementation, writing meaningful tests, and building practical SDET skills.

---

**Status:** Learning and development in progress.