# Pytest — Complete Study Notes for SDET

## PART 1: PYTEST FUNDAMENTALS

### 1. What is pytest?

pytest is a Python testing framework used to write, organize and execute automated tests.

It supports:
- Test discovery.
- Assertions.
- Fixtures.
- Parametrization.
- Markers.
- Setup and teardown.
- Plugins.
- Test reporting.
- Mocking.

Install:

```powershell
uv add --dev pytest
```

Run tests:

```powershell
uv run pytest
```

Run with detailed output:

```powershell
uv run pytest -v
```

### 2. Why use pytest?

Compared with writing tests manually, pytest provides:
- Simple test syntax.
- Powerful fixtures.
- Automatic test discovery.
- Detailed assertion failures.
- Reusable setup and teardown.
- Plugin ecosystem.

### 3. Basic pytest test

```python
def add(a, b):
    return a + b


def test_add():
    result = add(10, 20)

    assert result == 30
```

Important:
- Test function names normally begin with `test_`.
- Assertions verify expected behavior.
- pytest reports whether the test passed or failed.

### 4. Test discovery rules

By default, pytest discovers:
- Files named `test_*.py` or `*_test.py`.
- Functions beginning with `test_`.
- Test methods beginning with `test_` inside test classes named `Test...`.

Example:

```text
project/
├── test_users.py
├── test_orders.py
└── tests/
    └── test_payments.py
```

Avoid naming test classes with an `__init__` constructor because pytest does not collect ordinary test classes that define one.

## PART 2: ASSERTIONS

### 5. What is an assertion?

An assertion checks whether an actual result matches the expected condition.

```python
def test_user():
    user = {
        "id": 101,
        "name": "Rahul"
    }

    assert user["id"] == 101
    assert user["name"] == "Rahul"
```

If an assertion fails, pytest reports the failure.

### 6. Common assertions

```python
assert actual == expected
assert actual != expected

assert value is None
assert value is not None

assert user_id in user_ids
assert "error" in response_text

assert isinstance(result, dict)
assert len(users) == 3
```

### 7. Multiple assertions in one test

```python
def test_get_user(client):

    response = client.get("/users/1")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "Rahul"
    assert "email" in data
```

Use multiple assertions when they validate related behavior from the same operation.

Do not combine unrelated scenarios into one large test.

## PART 3: PYTEST FIXTURES

### 8. What is a fixture?

A fixture provides reusable setup and teardown functionality for tests.

Example:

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

pytest automatically injects a fixture when the test requests it by name.

### 9. Why use fixtures?

Without fixtures, you might repeat setup code in multiple tests.

Fixtures help:
- Reuse setup logic.
- Manage resources.
- Avoid duplicated code.
- Provide test isolation.
- Perform cleanup.

### 10. Fixture using yield

```python
import pytest


@pytest.fixture
def api_client():

    client = create_api_client()

    yield client

    client.close()
```

Execution sequence:

1. Execute setup code.
2. Yield the resource to the test.
3. Execute the test.
4. Run teardown code after the test finishes.

The code after `yield` is executed during fixture teardown.

### 11. Fixture scopes

| Scope | Lifetime |
|---|---|
| function | Once per test function |
| class | Once per test class |
| module | Once per test module |
| package | Once per package |
| session | Once per pytest session |

Example:

```python
@pytest.fixture(scope="session")
def base_url():
    return "http://localhost:8000"
```

Function scope is the default.

Use broader scopes only when sharing the resource is safe.

### 12. Fixture dependency

A fixture can request another fixture.

```python
@pytest.fixture
def user_payload():
    return {
        "name": "Rahul",
        "email": "rahul@example.com"
    }


@pytest.fixture
def created_user(client, user_payload):

    response = client.post(
        "/users",
        json=user_payload
    )

    assert response.status_code == 201

    return response.json()
```

Here, `created_user` depends on `client` and `user_payload`.

pytest resolves the dependencies automatically.

### 13. conftest.py

`conftest.py` stores shared fixtures and pytest configuration.

Example:

```text
tests/
├── conftest.py
├── test_users.py
└── test_orders.py
```

A fixture defined in an applicable `conftest.py` can be used by test modules below it without importing it manually.

You can also use `conftest.py` for:
- Shared fixtures.
- Hooks.
- Common test configuration.
- Plugin-related setup.

## PART 4: PARAMETRIZATION

### 14. What is parametrization?

Parametrization runs the same test function with multiple input combinations.

Example:

```python
import pytest


@pytest.mark.parametrize(
    "a, b, expected",
    [
        (2, 3, 5),
        (10, 20, 30),
        (5, 5, 10)
    ]
)
def test_add(a, b, expected):

    assert a + b == expected
```

One test function runs three times with different values.

### 15. API parametrization

```python
@pytest.mark.parametrize(
    "user_id, expected_status",
    [
        (1, 200),
        (999, 404),
        ("abc", 422)
    ]
)
def test_get_user(client, user_id, expected_status):

    response = client.get(f"/users/{user_id}")

    assert response.status_code == expected_status
```

This is useful for positive and negative API test scenarios.

### 16. Parametrize with descriptive IDs

```python
@pytest.mark.parametrize(
    "user_id, expected_status",
    [
        (1, 200),
        (999, 404),
        ("abc", 422)
    ],
    ids=[
        "existing-user",
        "missing-user",
        "invalid-user-id"
    ]
)
def test_get_user(client, user_id, expected_status):

    response = client.get(f"/users/{user_id}")

    assert response.status_code == expected_status
```

The IDs make test reports easier to understand.

## PART 5: MARKERS

### 17. What are pytest markers?

Markers classify tests and help select which tests to execute.

Common built-in markers:
- `skip`
- `skipif`
- `xfail`
- `parametrize`
- `usefixtures`

Custom markers can classify test suites.

### 18. Custom markers

```python
import pytest


@pytest.mark.smoke
def test_get_user():
    pass


@pytest.mark.regression
def test_delete_user():
    pass


@pytest.mark.integration
def test_database_integration():
    pass
```

Register custom markers in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
markers = [
    "smoke: critical application tests",
    "regression: regression test cases",
    "integration: integration tests"
]
```

### 19. Run tests by marker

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

Run smoke or regression:

```powershell
uv run pytest -m "smoke or regression"
```

### 20. Difference between -m and -k

| Option | Purpose |
|---|---|
| `-m` | Selects tests by marker |
| `-k` | Selects tests by name or expression |

Example:

```powershell
uv run pytest -k delete
```

This selects tests whose names match the expression.

## PART 6: SKIP AND XFAIL

### 21. Skip a test

Use `skip` when a test should not run.

```python
@pytest.mark.skip(reason="Feature not implemented")
def test_new_feature():
    assert True
```

### 22. Conditional skip

```python
import sys
import pytest


@pytest.mark.skipif(
    sys.platform == "win32",
    reason="Not supported on Windows"
)
def test_linux_only_feature():
    pass
```

### 23. Expected failure

Use `xfail` when a known issue means the test is expected to fail.

```python
@pytest.mark.xfail(
    reason="Known application defect"
)
def test_known_bug():
    assert 2 + 2 == 5
```

Important:
- `skip` means do not execute the test.
- `xfail` means execute the test but expect failure.

An unexpected pass is reported as XPASS.

Do not use `xfail` to hide failures that should be fixed.

## PART 7: SETUP AND TEARDOWN

### 24. Fixture setup and teardown

```python
@pytest.fixture
def database():

    db = create_database()

    yield db

    db.close()
```

Setup happens before the test.

Teardown happens after the test.

### 25. Why is teardown important?

Teardown helps prevent:
- Open database connections.
- Unclosed HTTP clients.
- Temporary files.
- Test data collisions.
- Resource leaks.

### 26. Cleanup using try/finally

```python
def test_create_user(client):

    user_id = None

    try:
        response = client.post(
            "/users",
            json={
                "name": "Tester",
                "email": "tester@example.com"
            }
        )

        assert response.status_code == 201

        user_id = response.json()["id"]

    finally:
        if user_id is not None:
            client.delete(f"/users/{user_id}")
```

`finally` executes even when an assertion inside `try` fails.

A fixture with `yield` is often a cleaner way to centralize cleanup for resources shared across tests.

## PART 8: PYTEST HOOKS

### 27. What are pytest hooks?

Hooks allow you to customize pytest's behavior during different stages of a test run.

Example:

```python
def pytest_sessionstart(session):
    print("Test session started")
```

This hook runs when the pytest session starts.

Another example:

```python
def pytest_sessionfinish(session, exitstatus):
    print("Test session finished")
```

These hooks can be defined in `conftest.py` or a pytest plugin.

Common hooks:
- `pytest_sessionstart`
- `pytest_sessionfinish`
- `pytest_collection_modifyitems`
- `pytest_runtest_setup`
- `pytest_runtest_teardown`

Use hooks when ordinary fixtures or configuration are not sufficient.

## PART 9: TEST SELECTION AND EXECUTION

### 28. Important pytest commands

Run all tests:

```powershell
uv run pytest
```

Verbose output:

```powershell
uv run pytest -v
```

Run one test file:

```powershell
uv run pytest tests/test_users.py
```

Run one test function:

```powershell
uv run pytest tests/test_users.py::test_get_user
```

Run tests by name:

```powershell
uv run pytest -k delete
```

Run by marker:

```powershell
uv run pytest -m smoke
```

Stop after the first failure:

```powershell
uv run pytest -x
```

Show print statements:

```powershell
uv run pytest -s
```

Show extra summary information:

```powershell
uv run pytest -ra
```

Run tests in parallel when using pytest-xdist:

```powershell
uv add --dev pytest-xdist
uv run pytest -n auto
```

Parallel tests require careful test isolation. Avoid sharing mutable test data or a database unsafely.

## PART 10: REPORTING

### 29. pytest-html

Install:

```powershell
uv add --dev pytest-html
```

Generate an HTML report:

```powershell
uv run pytest --html=reports/report.html --self-contained-html
```

The report contains test execution results and failure information.

### 30. JUnit XML report

```powershell
uv run pytest --junitxml=reports/junit.xml
```

JUnit XML is useful for CI systems that consume machine-readable test results.

## PART 11: MOCKING

### 31. What is mocking?

Mocking replaces a real dependency with a controlled test implementation.

It is useful when:
- An external API is unavailable.
- You need to simulate an error.
- You want deterministic test responses.
- You want to test one component independently.

### 32. pytest monkeypatch

```python
def get_status():
    return "production"


def test_get_status(monkeypatch):

    monkeypatch.setattr(
        __name__,
        "get_status",
        lambda: "testing"
    )

    assert get_status() == "testing"
```

`monkeypatch` temporarily replaces an attribute and restores it after the test.

### 33. unittest.mock

```python
from unittest.mock import Mock


def test_payment():

    payment_service = Mock()

    payment_service.charge.return_value = "success"

    result = payment_service.charge(100)

    assert result == "success"

    payment_service.charge.assert_called_once_with(100)
```

Mock objects can also verify whether methods were called with expected arguments.

### 34. HTTPX MockTransport

HTTPX provides a mock transport for testing HTTP clients without making real network calls.

```python
import httpx


def mock_handler(request):

    return httpx.Response(
        200,
        json={
            "id": 101,
            "name": "Rahul"
        }
    )


transport = httpx.MockTransport(mock_handler)

client = httpx.Client(
    base_url="https://test.example.com",
    transport=transport
)

response = client.get("/users/101")

assert response.status_code == 200

client.close()
```

This is particularly useful for testing reusable API client classes.

## PART 12: TEST ISOLATION AND SHARED STATE

### 35. What is test isolation?

Test isolation means one test should not unexpectedly affect another test.

Bad example:

```python
users = []


def test_add_user():
    users.append("Rahul")


def test_user_count():
    assert len(users) == 0
```

The second test depends on shared mutable state and can fail depending on execution order.

Better approach:

```python
import pytest


@pytest.fixture
def users():
    return []


def test_add_user(users):
    users.append("Rahul")
    assert users == ["Rahul"]


def test_user_count(users):
    assert len(users) == 0
```

Each test gets a fresh list because the fixture uses function scope.

### 36. Why should tests be independent?

Independent tests:
- Can run in different orders.
- Are easier to debug.
- Can run in parallel more safely.
- Avoid hidden dependencies.
- Produce more reliable results.

### 37. Avoid hardcoded shared test data

Use unique identifiers such as UUIDs for records created in integration tests.

Example:

```python
import uuid

email = f"tester-{uuid.uuid4().hex}@example.com"
```

This reduces collisions between repeated test runs.

## PART 13: PYTEST WITH FASTAPI

### 38. FastAPI TestClient

```python
from fastapi.testclient import TestClient


def test_health(client):

    response = client.get("/docs")

    assert response.status_code == 200
```

TestClient allows tests to interact with a FastAPI application without manually starting a separate HTTP server.

### 39. Dependency overrides

FastAPI dependencies can be replaced during tests.

Example:

```python
app.dependency_overrides[get_db] = override_get_db
```

This can provide an isolated test database instead of the normal application database.

Restore dependency overrides after the test to prevent state leaking into other tests.

### 40. TestClient vs HTTPX against Docker

| FastAPI TestClient | HTTPX against Docker |
|---|---|
| Calls the application in-process | Makes real HTTP requests |
| Does not require a separately running server | Requires a running server |
| Useful for fast application tests | Useful for deployment-style integration tests |
| Tests application behavior | Tests the running service over the network |

Both are valuable. They test different boundaries.

## PART 14: ASYNC PYTEST

### 41. Why async testing?

Some applications and clients use asynchronous operations.

pytest can run async tests with an appropriate plugin.

One common option is `pytest-asyncio`.

Install:

```powershell
uv add --dev pytest-asyncio
```

Example:

```python
import pytest
import asyncio


@pytest.mark.asyncio
async def test_async_operation():

    await asyncio.sleep(0.1)

    assert True
```

The pytest-asyncio plugin manages the event loop for the test.

### 42. Async HTTPX testing

```python
import pytest
import httpx


@pytest.mark.asyncio
async def test_async_request():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "https://jsonplaceholder.typicode.com/users/1"
        )

    assert response.status_code == 200
```

Remember:
- `async def` defines a coroutine.
- `await` waits for an asynchronous operation.
- `AsyncClient` performs asynchronous HTTP requests.

## PART 15: PYTEST CONFIGURATION

### 43. Configure pytest in pyproject.toml

Example:

```toml
[tool.pytest.ini_options]
testpaths = ["src/fastapi_sqlite_integration_testing/test"]

addopts = "-ra"

markers = [
    "smoke: critical tests",
    "regression: regression tests",
    "integration: integration tests"
]
```

This makes common configuration part of the project.

### 44. Why configure testpaths?

It tells pytest where to discover tests.

This is useful when the repository has a non-standard test directory.

### 45. What is addopts?

`addopts` supplies default command-line arguments.

For example:

```toml
addopts = "-ra"
```

means pytest displays an additional summary of skipped, failed and other non-passing test outcomes.

## PART 16: PYTEST IN GITHUB ACTIONS

### 46. Why use pytest in CI?

Running tests automatically on code changes helps catch defects before merging.

A typical pipeline:

```text
Developer pushes code
        |
        v
GitHub Actions starts
        |
        v
Install Python and dependencies
        |
        v
Run pytest
        |
        v
Generate reports
        |
        v
Pass or fail the workflow
```

### 47. Example GitHub Actions test command

```yaml
- name: Run tests
  run: uv run pytest -v
```

A nonzero pytest exit code causes the workflow step to fail.

This helps prevent broken changes from silently passing through CI.

## PART 17: PYTEST INTERVIEW QUESTIONS

**Q1. What is pytest?**

A Python testing framework for writing and executing automated tests.

**Q2. What is a fixture?**

A reusable mechanism for preparing test resources and cleaning them up.

**Q3. What is conftest.py?**

A shared pytest configuration and fixture file.

**Q4. What are fixture scopes?**

They determine how long a fixture instance is reused: function, class, module, package or session.

**Q5. What is parametrization?**

Running the same test function with multiple input combinations.

**Q6. What is the difference between -m and -k?**

`-m` selects by marker; `-k` selects by test name or expression.

**Q7. What is the difference between skip and xfail?**

Skip prevents execution. Xfail executes a test that is expected to fail.

**Q8. What is fixture teardown?**

Cleanup code executed after the test using the fixture finishes.

**Q9. What is monkeypatch?**

A pytest fixture for temporarily modifying attributes, environment variables or other state.

**Q10. What is test isolation?**

Ensuring that tests do not unintentionally depend on or modify one another's state.

**Q11. What is a pytest hook?**

An extension point that allows customization of pytest's execution lifecycle.

**Q12. How can you run tests in parallel?**

Use a plugin such as pytest-xdist with `pytest -n auto`, provided tests are safe to execute concurrently.

**Q13. What is the difference between unit and integration testing?**

Unit tests verify isolated components. Integration tests verify interactions between components.

**Q14. How do you generate an HTML report?**

Install pytest-html and run pytest with `--html` and `--self-contained-html`.

**Q15. How does pytest work with FastAPI?**

It can use FastAPI TestClient, fixtures, dependency overrides and assertions to test endpoints.

## PART 18: PYTESTFORGE PROJECT EXPERIENCE

Your PyTestForge project demonstrates:

- pytest test discovery.
- Assertions.
- Shared fixtures.
- Fixture setup and teardown.
- Parametrized tests.
- Custom markers.
- API testing.
- FastAPI TestClient.
- HTTPX Docker integration tests.
- MockTransport.
- Database validation.
- Cleanup using `finally`.
- GitHub Actions CI.
- HTML reporting.

Your latest reported test result was **33 passed, 1 warning**.

Remember that a passing suite demonstrates the tested behavior, not complete application correctness.

## FINAL REVISION CHECKLIST

- [ ] Write a pytest test independently.
- [ ] Explain assertions.
- [ ] Create fixtures.
- [ ] Implement fixture teardown.
- [ ] Explain fixture scopes.
- [ ] Use conftest.py.
- [ ] Write parametrized tests.
- [ ] Register and use custom markers.
- [ ] Explain skip and xfail.
- [ ] Use monkeypatch and Mock.
- [ ] Explain test isolation.
- [ ] Generate HTML and JUnit reports.
- [ ] Test FastAPI endpoints.
- [ ] Test real HTTP endpoints in Docker.
- [ ] Run pytest in GitHub Actions.
- [ ] Explain the architecture of PyTestForge.

**Mastery rule:** You should be able to write fixtures, parametrized tests, API assertions and cleanup logic without copying the notes. Explaining the concept alone is not enough.