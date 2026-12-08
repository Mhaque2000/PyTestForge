# FastAPI + SQLite: Study Notes

## 1. Request and Response Models

Request and response models represent different API contracts.

### Request model (`UserCreate`)

- Defines what the client is allowed or required to send.
- Validates incoming request data.
- Rejects missing or invalid fields.
- Can reject unexpected fields using `extra="forbid"`.

### Response model (`UserResponse`)

- Defines what the API promises to return.
- Validates outgoing response data.
- Filters out fields that are not part of the response schema.
- Helps prevent accidental exposure of sensitive information, such as passwords.

**Why keep them separate?**

The client might need to send a password when creating an account, but the API should never return that password. Separate models allow different fields and validation rules for requests and responses.

## 2. Pydantic Configuration

```python
model_config = ConfigDict(
    strict=True,
    extra="forbid"
)
```

- `strict=True`: Enables strict validation and reduces automatic type coercion.
- `extra="forbid"`: Rejects unexpected fields instead of silently ignoring them.

### Field constraints

```python
name: str = Field(
    min_length=1,
    max_length=100
)
```

- `min_length=1`: Requires at least one character.
- `max_length=100`: Limits the name to 100 characters.
- Note: These constraints alone do not reject whitespace-only strings.

```python
email: EmailStr
```

- Validates the email format.
- Requires the `email-validator` package.

### Custom field validation

Use `field_validator` when basic field constraints are not enough.

```python
from pydantic import field_validator

@field_validator("name")
@classmethod
def validate_name(cls, value):
    value = value.strip()

    if not value:
        raise ValueError("Name cannot contain only spaces")

    return value
```

- `strip()` removes leading and trailing whitespace.
- Whitespace-only names are rejected.
- Valid names are normalized before processing.
- `ValueError` causes Pydantic validation to fail, normally producing HTTP 422 in FastAPI.

## 3. SQLite Connection

```python
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection
```

- `sqlite3.connect()` opens a connection to the database.
- `row_factory` controls how query results are represented.
- `sqlite3.Row` allows accessing returned values using column names as well as indexes.
- It does not change the database table or its stored data.

### Difference between `get_connection()` and `get_db()`

| Function | Purpose |
|---|---|
| `get_connection()` | Returns a SQLite connection directly. |
| `get_db()` | Generator dependency managed by FastAPI. |

Example:

```python
connection = get_connection()
```

This returns a connection that can be used directly:

```python
connection.execute("SELECT * FROM users")
```

However:

```python
connection = get_db()
```

returns a generator object, not a database connection.

FastAPI manages `get_db()` and obtains the yielded connection automatically.

## 4. FastAPI Dependency Injection

```python
def get_db():
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
```

### Why use `yield`?

- Code before `yield` runs during dependency setup.
- The yielded connection is provided to the endpoint.
- Code after `yield` runs during dependency cleanup.
- The `finally` block ensures the database connection is closed.

### What does `Depends(get_db)` do?

```python
def get_user(user_id: int, db=Depends(get_db)):
    ...
```

- Tells FastAPI that the endpoint needs the `get_db` dependency.
- FastAPI calls the dependency and injects its yielded connection.
- Multiple endpoints can reuse the same dependency.
- Database connection management stays in one place instead of being repeated in every endpoint.

**Important:** This is FastAPI dependency cleanup, not specifically pytest teardown. Pytest fixtures also use `yield`, but pytest manages their lifecycle.

## 5. FastAPI Dependency Overrides

Dependency overrides allow tests to replace production dependencies with test dependencies.

```python
app.dependency_overrides[get_db] = override_get_db
```

### Why are overrides useful?

- Tests can use a separate database.
- Production code does not need to be modified.
- Tests become easier to isolate.
- Dependencies can be replaced with controlled test implementations.

### Example test dependency

```python
def override_get_db():
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
```

### Restore previous overrides

```python
previous_overrides = app.dependency_overrides.copy()

app.dependency_overrides[get_db] = override_get_db

try:
    yield test_client
finally:
    app.dependency_overrides = previous_overrides
```

Restoring previous overrides is safer than clearing all overrides because other tests might have registered their own.

## 6. Temporary Database and Test Isolation

Pytest provides `tmp_path` to create a temporary directory for each test.

```python
@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test.db"

    monkeypatch.setattr(
        main,
        "DB_PATH",
        str(test_db_path)
    )

    main.create_table()

    # Register test dependency override here.
```

Important execution order:

1. Create the temporary database path.
2. Change `DB_PATH` using `monkeypatch`.
3. Create the database table.
4. Register the dependency override.
5. Execute the test.
6. Restore the dependency overrides.

**Why create the table after changing `DB_PATH`?**

Because `create_table()` must create the table in the temporary test database, not the production database.

### Test isolation

Each test receives its own temporary database.

This prevents:

- Test data leaking between tests.
- Tests depending on execution order.
- Accidental changes to production data.

## 7. SQL Execution and Transactions

```python
cursor = db.execute(
    "INSERT INTO users (name, email) VALUES (?, ?)",
    (user.name, user.email)
)
```

- `execute()` executes the SQL statement.
- `?` placeholders safely bind values to the query.
- `cursor.lastrowid` gives the ID generated by an insert.

```python
db.commit()
```

- Saves pending database changes.
- Without committing, changes may not be persisted.

## 8. Fetching Database Results

```python
result = db.execute(
    "SELECT * FROM users WHERE id = ?",
    (user_id,)
).fetchone()
```

- `fetchone()` returns one matching row.
- If no row matches, it returns `None`.
- `dict(result)` converts a SQLite Row into a regular Python dictionary.
- `(user_id,)` is a single-item tuple. The comma is important.

Other useful methods:

- `fetchall()`: Returns all matching rows.
- `fetchmany(n)`: Returns up to `n` rows.

## 9. HTTP Exception Handling

```python
if result is None:
    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
```

- `HTTPException` allows an endpoint to return an intentional HTTP error.
- `404` means the requested resource was not found.
- FastAPI converts the exception into an HTTP response.

Useful status codes:

| Status | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Validation Error |
| 500 | Internal Server Error |

## 10. Response Models in FastAPI

```python
@app.get(
    "/users/{user_id}",
    response_model=UserResponse
)
```

- `response_model` defines the expected response structure.
- FastAPI validates the returned data against the model.
- Fields outside the model are normally filtered out.
- Invalid response data can cause a server-side response validation error.

Request models and response models should represent separate API contracts.

## 11. Database Table Creation

```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL
);
```

- `CREATE TABLE IF NOT EXISTS` creates a table only if it doesn't already exist.
- `commit()` saves the schema change.
- `close()` releases the database connection.
- Avoid creating the database automatically when importing the application module during tests. Let the test fixture control database setup and isolation.

**Important:** `CREATE TABLE IF NOT EXISTS` does not modify an existing table. Existing databases need a schema migration when constraints or columns change.

## 12. Database Constraints: UNIQUE

A database constraint protects data integrity.

Example:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
```

The important part:

```sql
email TEXT NOT NULL UNIQUE
```

- `NOT NULL`: Email cannot be NULL.
- `UNIQUE`: Duplicate email values are not allowed.

The database enforces this rule even if two different API requests attempt to insert the same email.

### SQLite IntegrityError

When a database constraint is violated, SQLite can raise:

```python
sqlite3.IntegrityError
```

Example:

```python
connection.execute(
    "INSERT INTO users (name, email) VALUES (?, ?)",
    ("Amit", "amit@example.com")
)

connection.commit()
```

A second insertion using the same email violates the UNIQUE constraint.

## 13. Testing Expected Exceptions with pytest

Use `pytest.raises()` to verify that an expected exception occurs.

```python
with pytest.raises(sqlite3.IntegrityError):
    connection.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        ("Rahul", "amit@example.com")
    )
```

Meaning:

- Execute the statement inside the block.
- Expect `sqlite3.IntegrityError`.
- If the exception occurs, the assertion passes.
- If no exception occurs, the test fails.

This is called exception testing.

### Verify database integrity

```python
result = connection.execute(
    "SELECT COUNT(*) FROM users"
).fetchone()

assert result[0] == 1
```

This confirms that only one user record exists after the duplicate insertion attempt.

**Important:** Commit the first insertion before attempting the duplicate insertion when testing this behavior.

## 14. HTTP 409 Conflict: Next Implementation

The database constraint is now tested directly.

The next step is to handle the database exception inside the FastAPI endpoint and return an appropriate HTTP response.

Expected behavior:

| Scenario | Expected response |
|---|---|
| First user creation | 201 Created |
| Duplicate email | 409 Conflict |
| Missing email | 422 Validation Error |
| Invalid email | 422 Validation Error |

The database should remain the final protection against duplicate records, even if the API performs an initial duplicate check.

## 15. Current Test Suite Progress

Latest confirmed test execution:

```text
collected 16 items

16 passed, 1 warning in 1.76s
```

The suite currently covers:

- User creation and database persistence.
- GET user.
- User not found.
- Test database isolation.
- Missing email.
- Invalid email.
- Invalid name.
- Empty name.
- Extra request fields.
- Response schema.
- Temporary database usage.
- Whitespace-only name rejection.
- Valid name acceptance.
- Name trimming.
- Duplicate email constraint.

Earlier repeatability test:

```text
60 passed, 1 warning in 3.37s
```

This was 12 tests executed five times.

**Existing warning:** Starlette reports a deprecation warning concerning its use of HTTPX in `TestClient`. It is not currently causing test failures. Review dependency compatibility before changing package versions.

## 16. Learning Roadmap: Next Topics

1. Handle duplicate email with HTTP 409.
2. Test duplicate-email API behavior and database persistence.
3. Improve API error handling and transaction management.
4. Organize the framework into reusable modules.
5. Add logging and configuration management.
6. Git, Docker, and CI pipeline basics.
7. Build the AI Agent Reliability Testing Platform.
8. Learn LLM evaluation, hallucination testing, RAG evaluation, and agent reliability testing.

**Career direction:** Python SDET → AI Quality / LLM Evaluation / AI Reliability Engineering.

The goal is to build a portfolio project that demonstrates practical testing ability, not just familiarity with tools.
