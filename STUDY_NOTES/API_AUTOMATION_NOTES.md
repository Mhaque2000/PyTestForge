# API Automation Testing — Complete Study Notes

## PART 1: API TESTING FUNDAMENTALS

### 1. What is API testing?

API testing verifies that an application's Application Programming Interfaces work correctly.

It checks:
- HTTP status codes.
- Response body.
- Response headers.
- Data types.
- Request validation.
- Authentication and authorization.
- Database changes.
- Error handling.
- Response time.

Example:

A client sends:

```http
GET /users/101
```

The API should return:

```json
{
  "id": 101,
  "name": "Rahul",
  "email": "rahul@example.com"
}
```

An API test verifies that the response matches the expected behavior.

### 2. What is an API?

An API is an interface that allows two software systems to communicate.

Example:

A frontend application sends a request to a backend API to retrieve user details.

```text
Frontend
    |
    | HTTP Request
    v
Backend API
    |
    v
Database
    |
    v
Backend API
    |
    | HTTP Response
    v
Frontend
```

### 3. What is REST API?

REST stands for Representational State Transfer.

REST APIs commonly use HTTP methods to interact with resources.

| HTTP method | Purpose | Example |
|---|---|---|
| GET | Retrieve data | GET /users/101 |
| POST | Create data | POST /users |
| PUT | Replace a resource | PUT /users/101 |
| PATCH | Partially update a resource | PATCH /users/101 |
| DELETE | Delete a resource | DELETE /users/101 |

### 4. What is an HTTP request?

An HTTP request contains:

- Method.
- URL.
- Headers.
- Query parameters.
- Path parameters.
- Optional request body.

Example:

```http
POST /users
Content-Type: application/json
```

Request body:

```json
{
  "name": "Rahul",
  "email": "rahul@example.com"
}
```

### 5. What is an HTTP response?

An HTTP response contains:

- Status code.
- Response headers.
- Response body, when applicable.

Example:

```http
HTTP/1.1 201 Created
Content-Type: application/json
```

```json
{
  "id": 101,
  "name": "Rahul",
  "email": "rahul@example.com"
}
```

## PART 2: HTTP STATUS CODES

### 6. Important status codes

| Status | Meaning | Typical use |
|---|---|---|
| 200 | OK | Successful GET |
| 201 | Created | Successful POST |
| 202 | Accepted | Request accepted for processing |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Invalid request |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource doesn't exist |
| 405 | Method Not Allowed | Unsupported HTTP method |
| 409 | Conflict | Duplicate resource |
| 415 | Unsupported Media Type | Unsupported request content type |
| 422 | Unprocessable Content | Validation failure |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server-side failure |
| 502 | Bad Gateway | Invalid upstream response |
| 503 | Service Unavailable | Service temporarily unavailable |
| 504 | Gateway Timeout | Upstream timeout |

Important distinction:

A 404 response is an HTTP response, not automatically a Python exception.

You should test the status code expected for each scenario.

## PART 3: PYTHON HTTPX

### 7. What is HTTPX?

HTTPX is a Python HTTP client library used to send HTTP requests.

It supports:
- Synchronous requests.
- Asynchronous requests.
- Connection pooling.
- Authentication.
- Headers.
- Timeouts.
- Mock transports.

Install:

```powershell
uv add httpx
```

### 8. Simple GET request

```python
import httpx

response = httpx.get(
    "https://jsonplaceholder.typicode.com/users/1"
)

print(response.status_code)
print(response.json())
```

Important response attributes:

| Attribute | Purpose |
|---|---|
| `status_code` | HTTP status |
| `headers` | Response headers |
| `text` | Response body as text |
| `json()` | Parses JSON response |
| `url` | Request URL |
| `raise_for_status()` | Raises an HTTPStatusError for unsuccessful status codes |

### 9. POST request

```python
import httpx

payload = {
    "name": "Rahul",
    "email": "rahul@example.com"
}

response = httpx.post(
    "https://api.example.com/users",
    json=payload
)

assert response.status_code == 201
```

Use `json=` to send a JSON request body.

### 10. Query parameters

```python
response = httpx.get(
    "https://api.example.com/users",
    params={"status": "active", "limit": 10}
)
```

This produces query parameters in the URL.

Example:

```text
/users?status=active&limit=10
```

### 11. Headers and authentication

```python
headers = {
    "Authorization": "Bearer YOUR_TOKEN",
    "Content-Type": "application/json"
}

response = httpx.get(
    "https://api.example.com/users",
    headers=headers
)
```

Never commit real authentication tokens or passwords to GitHub.

Use environment variables or an appropriate secrets manager.

### 12. HTTPX Client

Instead of creating a separate top-level request every time, use a reusable client.

```python
import httpx

with httpx.Client(
    base_url="https://api.example.com",
    timeout=10
) as client:

    response = client.get("/users")
    print(response.status_code)
```

Benefits:
- Reuses connection pools.
- Shares headers and authentication configuration.
- Centralizes timeout settings.
- Simplifies API client design.

The context manager automatically closes the client.

### 13. HTTPX exception handling

```python
import httpx

try:
    response = httpx.get(
        "https://api.example.com/users",
        timeout=5
    )

except httpx.TimeoutException:
    print("Request timed out")

except httpx.ConnectError:
    print("Unable to connect to server")
```

Important exceptions:

| Exception | Meaning |
|---|---|
| `httpx.TimeoutException` | Request timed out |
| `httpx.ConnectError` | Connection could not be established |
| `httpx.RequestError` | Request-related transport failure |
| `httpx.HTTPStatusError` | Unsuccessful status after calling `raise_for_status()` |

## PART 4: API AUTOMATION FRAMEWORK DESIGN

### 14. Why build an API automation framework?

Instead of writing HTTP requests repeatedly inside every test, create reusable API clients.

Benefits:
- Less duplicated code.
- Easier maintenance.
- Reusable authentication and headers.
- Centralized configuration.
- Better separation of responsibilities.

### 15. Recommended project structure

```text
api_automation/
│
├── clients/
│   ├── base_client.py
│   └── user_client.py
│
├── tests/
│   └── test_users.py
│
├── conftest.py
│
├── pyproject.toml
└── README.md
```

### 16. Base API client

```python
import httpx

class BaseAPIClient:

    def __init__(self, base_url, token=None, transport=None):

        headers = {
            "Content-Type": "application/json"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.client = httpx.Client(
            base_url=base_url,
            headers=headers,
            timeout=10,
            transport=transport
        )

    def get(self, endpoint):
        return self.client.get(endpoint)

    def post(self, endpoint, payload):
        return self.client.post(
            endpoint,
            json=payload
        )

    def delete(self, endpoint):
        return self.client.delete(endpoint)

    def close(self):
        self.client.close()
```

Responsibilities:
- Configure the HTTP client.
- Set common headers.
- Configure authentication.
- Define reusable HTTP methods.
- Close the client.

### 17. User API client

```python
from clients.base_client import BaseAPIClient

class UserAPIClient(BaseAPIClient):

    def get_user(self, user_id):
        return self.get(f"/users/{user_id}")

    def create_user(self, payload):
        return self.post("/users", payload)

    def delete_user(self, user_id):
        return self.delete(f"/users/{user_id}")
```

The user client inherits common functionality from the base client.

### 18. Why use inheritance?

Inheritance allows a child class to reuse functionality from a parent class.

Example:

```python
class BaseAPIClient:
    def get(self, endpoint):
        pass

class UserAPIClient(BaseAPIClient):
    def get_user(self, user_id):
        return self.get(f"/users/{user_id}")
```

`UserAPIClient` inherits the `get()` method.

### 19. What is super()?

`super()` calls functionality from the parent class.

Example:

```python
class BaseAPIClient:

    def __init__(self, base_url):
        self.base_url = base_url


class UserAPIClient(BaseAPIClient):

    def __init__(self, base_url, user_type):
        super().__init__(base_url)
        self.user_type = user_type
```

Without `super().__init__()`, the parent's initialization would not execute in this example.

If a child class does not define its own constructor, Python can use the inherited parent constructor automatically.

## PART 5: PYTEST FUNDAMENTALS

### 20. What is pytest?

pytest is a Python testing framework.

It provides:
- Test discovery.
- Fixtures.
- Parametrization.
- Assertions.
- Markers.
- Test reporting.
- Plugin support.

Install:

```powershell
uv add --dev pytest
```

Run tests:

```powershell
uv run pytest -v
```

### 21. Basic test

```python
def test_get_user(client):

    response = client.get("/users/101")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 101
    assert data["name"] == "Rahul"
```

pytest discovers functions beginning with `test_` by default.

### 22. What is a fixture?

A fixture provides reusable setup and teardown functionality for tests.

```python
import pytest

@pytest.fixture
def sample_user():
    return {
        "name": "Rahul",
        "email": "rahul@example.com"
    }


def test_user_name(sample_user):
    assert sample_user["name"] == "Rahul"
```

pytest injects the fixture based on its name.

### 23. Fixture using yield

```python
@pytest.fixture
def api_client():

    client = BaseAPIClient(
        base_url="https://api.example.com"
    )

    yield client

    client.close()
```

Execution order:

1. Setup.
2. Yield the resource to the test.
3. Test executes.
4. Teardown executes.

### 24. Fixture scopes

| Scope | Lifetime |
|---|---|
| function | Once per test function |
| class | Once per test class |
| module | Once per module |
| session | Once per pytest session |

Function scope is the default.

Use function scope when tests need isolated data or independent resources.

### 25. conftest.py

`conftest.py` stores shared fixtures and pytest configuration.

Example:

```text
tests/
├── conftest.py
├── test_users.py
└── test_orders.py
```

Fixtures defined in the applicable `conftest.py` can be discovered by tests without importing them manually.

### 26. Parametrization

Parametrization runs one test function with multiple input combinations.

```python
import pytest

@pytest.mark.parametrize(
    "user_id, expected_status",
    [
        (101, 200),
        (999, 404),
        ("abc", 422)
    ]
)
def test_get_user_status(
    client,
    user_id,
    expected_status
):

    response = client.get(f"/users/{user_id}")

    assert response.status_code == expected_status
```

Benefits:
- Less duplicate code.
- Easy to add test cases.
- Clearer coverage of input variations.

### 27. pytest markers

Markers classify tests.

Example:

```python
import pytest

@pytest.mark.smoke
def test_get_user(client):
    pass


@pytest.mark.regression
def test_delete_user(client):
    pass


@pytest.mark.integration
def test_create_user_and_verify_database(client):
    pass
```

Register custom markers in `pyproject.toml`.

Run specific markers:

```powershell
uv run pytest -m smoke
```

Run smoke or regression:

```powershell
uv run pytest -m "smoke or regression"
```

Run by test name:

```powershell
uv run pytest -k delete
```

Difference:
- `-m` selects markers.
- `-k` selects tests based on names and expressions.

## PART 6: API MOCKING

### 28. What is mocking?

Mocking replaces a real external dependency with a controlled test implementation.

For API testing, this allows tests to simulate:
- Successful responses.
- 404 errors.
- Server errors.
- Network failures.
- Different HTTP methods.

### 29. HTTPX MockTransport

```python
import httpx

def mock_handler(request):

    if request.url.path == "/users/101":
        return httpx.Response(
            200,
            json={
                "id": 101,
                "name": "Rahul"
            }
        )

    return httpx.Response(
        404,
        json={"error": "Not found"}
    )


transport = httpx.MockTransport(mock_handler)

client = httpx.Client(
    base_url="https://test.example.com",
    transport=transport
)
```

`MockTransport` intercepts requests and returns the response produced by the handler.

No real network call is required.

### 30. Mocking vs integration testing

| Mock testing | Integration testing |
|---|---|
| Uses controlled simulated responses | Tests connected application components |
| Does not require a real API server | Requires the application or relevant dependencies |
| Fast and predictable | Verifies real interactions |
| Good for error scenarios | Good for end-to-end component verification |

## PART 7: DATABASE VALIDATION

### 31. Why validate the database?

A successful API response does not always prove that the database contains the correct data.

For create operations, verify that the record was actually stored.

For delete operations, verify that the record no longer exists.

### 32. SQLite connection

```python
import sqlite3

connection = sqlite3.connect("user.db")
cursor = connection.cursor()
```

### 33. Insert data safely

```python
cursor.execute(
    "INSERT INTO users (name, email) VALUES (?, ?)",
    ("Rahul", "rahul@example.com")
)

connection.commit()
```

Use parameterized SQL instead of formatting values directly into query strings.

### 34. Retrieve one record

```python
cursor.execute(
    "SELECT * FROM users WHERE id = ?",
    (101,)
)

result = cursor.fetchone()
```

`fetchone()` returns one row or `None` if no row exists.

### 35. Retrieve multiple records

```python
cursor.execute("SELECT * FROM users")

results = cursor.fetchall()
```

`fetchall()` returns all matching rows.

### 36. Validate an API operation against the database

Example test flow:

1. Send POST `/users`.
2. Verify HTTP 201.
3. Read the returned user ID.
4. Query SQLite using that ID.
5. Verify the stored name and email.

This checks API and database integration.

## PART 8: FASTAPI TESTING

### 37. What is FastAPI?

FastAPI is a Python framework for building APIs.

PyTestForge uses FastAPI to create its user endpoints.

### 38. What is Pydantic?

Pydantic validates and structures Python data using model definitions.

Example:

```python
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
```

Invalid request data can be rejected automatically by FastAPI with HTTP 422.

### 39. FastAPI TestClient

```python
from fastapi.testclient import TestClient

def test_get_user(client):
    response = client.get("/users/101")
    assert response.status_code == 200
```

FastAPI's TestClient allows tests to call the application without manually starting a separate HTTP server.

### 40. Dependency overrides

FastAPI dependencies can be replaced during tests.

Example:

```python
app.dependency_overrides[get_db] = override_get_db
```

This allows tests to use an isolated test database instead of the application's normal database.

Restore the original dependency overrides after the test to prevent shared state leaking into other tests.

### 41. Lifespan

FastAPI lifespan manages application startup and shutdown.

Example:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):

    create_table()

    yield

app = FastAPI(lifespan=lifespan)
```

Code before `yield` runs during startup.

Code after `yield` runs during shutdown.

## PART 9: DOCKER API INTEGRATION TESTING

### 42. What is Docker integration testing?

It means sending actual HTTP requests to an application running inside a Docker container.

Unlike FastAPI TestClient, these tests connect to a real HTTP server.

### 43. HTTPX Docker test

```python
import httpx

BASE_URL = "http://localhost:8000"


def test_docker_api_is_running():

    response = httpx.get(
        f"{BASE_URL}/docs",
        timeout=10
    )

    assert response.status_code == 200
```

### 44. Docker API fixture

```python
import pytest
import httpx

BASE_URL = "http://localhost:8000"


@pytest.fixture
def docker_api():

    with httpx.Client(
        base_url=BASE_URL,
        timeout=10
    ) as client:

        yield client
```

The context manager closes the HTTP client after the test.

### 45. Create and retrieve a Docker user

```python
def test_docker_create_and_get_user(docker_api):

    payload = {
        "name": "Docker Tester",
        "email": "docker.tester@example.com"
    }

    create_response = docker_api.post(
        "/users",
        json=payload
    )

    assert create_response.status_code == 201

    created_user = create_response.json()
    user_id = created_user["id"]

    get_response = docker_api.get(
        f"/users/{user_id}"
    )

    assert get_response.status_code == 200

    assert get_response.json()["email"] == payload["email"]
```

For repeatable tests, use unique email addresses, such as UUID-generated values.

### 46. Test cleanup with finally

```python
def test_docker_create_and_get_user(docker_api):

    user_id = None

    try:
        payload = {
            "name": "Docker Tester",
            "email": "unique@example.com"
        }

        create_response = docker_api.post(
            "/users",
            json=payload
        )

        assert create_response.status_code == 201

        user_id = create_response.json()["id"]

        get_response = docker_api.get(
            f"/users/{user_id}"
        )

        assert get_response.status_code == 200

    finally:
        if user_id is not None:
            delete_response = docker_api.delete(
                f"/users/{user_id}"
            )

            assert delete_response.status_code == 204
```

`finally` executes even when an assertion in the `try` block fails.

Note: If the API is unavailable, the cleanup request may also fail. More advanced cleanup handling can be added when needed.

## PART 10: ASYNC API TESTING

### 47. What is asynchronous API testing?

Asynchronous testing uses async functions to perform I/O operations without blocking the event loop while waiting.

HTTPX supports asynchronous requests through `AsyncClient`.

Example:

```python
import asyncio
import httpx

async def main():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "https://jsonplaceholder.typicode.com/users/1"
        )

        print(response.status_code)

asyncio.run(main())
```

Important concepts:

| Concept | Meaning |
|---|---|
| `async def` | Defines a coroutine function |
| `await` | Waits for an awaitable operation |
| `asyncio.run()` | Runs a coroutine from synchronous code |
| `asyncio.gather()` | Awaits multiple operations concurrently |
| `AsyncClient` | Asynchronous HTTP client |

Use async testing when the application or test workload benefits from asynchronous I/O.

Do not convert every synchronous test to async without a reason.

## PART 11: PYTEST COMMANDS

Run all tests:

```powershell
uv run pytest -v
```

Run a specific file:

```powershell
uv run pytest src/fastapi_sqlite_integration_testing/test/test_users.py -v
```

Run smoke tests:

```powershell
uv run pytest -m smoke
```

Run regression tests:

```powershell
uv run pytest -m regression
```

Run integration tests:

```powershell
uv run pytest -m integration
```

Generate an HTML report:

```powershell
uv run pytest --html=reports/report.html --self-contained-html
```

Run tests and stop after the first failure:

```powershell
uv run pytest -x
```

Show print output:

```powershell
uv run pytest -s
```

## PART 12: INTERVIEW QUESTIONS

**Q1. What is API testing?**

API testing verifies the correctness, reliability, security and behavior of application interfaces.

**Q2. What is the difference between GET and POST?**

GET retrieves resources. POST commonly creates a resource or submits data for processing.

**Q3. What is the difference between 401 and 403?**

401 means valid authentication is missing or not established. 403 means the server refuses access, commonly because the authenticated caller lacks permission.

**Q4. What is the difference between 404 and 500?**

404 indicates the requested resource was not found. 500 indicates an unexpected server-side error.

**Q5. What is HTTPX?**

A Python HTTP client library supporting synchronous and asynchronous requests.

**Q6. Why use HTTPX Client?**

It centralizes configuration and allows connection pooling and resource reuse.

**Q7. What is a pytest fixture?**

A reusable mechanism for preparing resources and performing cleanup around tests.

**Q8. What is parametrization?**

Running one test function with multiple sets of input values.

**Q9. What is mocking?**

Replacing a real dependency with a controlled test implementation.

**Q10. What is the difference between unit and integration testing?**

Unit testing checks a small component in isolation. Integration testing checks interactions between components.

**Q11. Why validate the database after POST?**

To verify that the API actually persisted the expected data.

**Q12. What is dependency injection in FastAPI?**

A mechanism for providing dependencies, such as database connections, to endpoint functions.

**Q13. What is `raise_for_status()`?**

An HTTPX response method that raises `HTTPStatusError` for unsuccessful HTTP status codes.

**Q14. Why should tests be independent?**

Independent tests reduce shared-state problems and make results more reliable regardless of execution order.

**Q15. Why use unique test data?**

It prevents collisions with existing records and makes repeated test runs more reliable.

## PART 13: PYTESTFORGE PROJECT EXPERIENCE

My PyTestForge project demonstrates:

- Reusable Python API client architecture.
- HTTPX request handling.
- FastAPI user endpoints.
- Pydantic validation.
- pytest fixtures.
- Parametrized API tests.
- Smoke, regression and integration markers.
- SQLite integration.
- Database verification.
- MockTransport.
- Docker-based HTTP integration testing.
- Automated cleanup.
- Docker volume persistence.
- GitHub Actions CI.

Latest reported local test result: 33 passed, 1 warning.

## FINAL REVISION CHECKLIST

Before an SDET interview, make sure you can explain and implement:

- [ ] HTTP methods and status codes.
- [ ] GET, POST, DELETE using HTTPX.
- [ ] Headers, authentication and query parameters.
- [ ] HTTPX Client and exception handling.
- [ ] Base API client and inheritance.
- [ ] pytest fixtures and teardown.
- [ ] Parametrization and markers.
- [ ] API mocking.
- [ ] Database validation using SQLite.
- [ ] FastAPI TestClient and dependency overrides.
- [ ] Real HTTP tests against Docker.
- [ ] Test cleanup using `finally`.
- [ ] Basic asynchronous HTTP requests.

**Important:** Understanding a topic and independently implementing it are different skills. Practise writing the framework components without copying the examples before claiming mastery.
