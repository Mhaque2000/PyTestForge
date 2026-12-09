import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from pydantic import (
    BaseModel,
    EmailStr,
    ConfigDict,
    Field,
    field_validator
)


# ==================================================
# 1. REQUEST MODEL
# ==================================================

class UserCreate(BaseModel):
    """
    Define and validate the data accepted when creating a user.

    Invalid request data is automatically rejected by FastAPI
    with HTTP 422.
    """

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    # Require a non-empty name with a maximum length of 100 characters.
    name: str = Field(
        min_length=1,
        max_length=100
    )

    # Validate the email address format.
    email: EmailStr

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        """
        Remove leading and trailing whitespace.

        Reject names containing only whitespace characters.
        """
        value = value.strip()

        if not value:
            raise ValueError("Name cannot contain only spaces")

        return value


# ==================================================
# 2. RESPONSE MODEL
# ==================================================

class UserResponse(BaseModel):
    """
    Define the structure of a successful user API response.

    FastAPI validates the returned data against this model.
    Only the declared response fields are exposed to the client.
    """

    id: int
    name: str = Field(min_length=1)
    email: EmailStr


# ==================================================
# 3. APPLICATION CONFIGURATION
# ==================================================

# Default production database path.
#
# During testing, pytest temporarily replaces DB_PATH
# with a separate temporary database using monkeypatch.

DB_PATH = "user.db"


# ==================================================
# 4. DATABASE CONNECTION
# ==================================================

def get_connection():
    """
    Create and return a SQLite database connection.

    The connection uses the database currently configured
    through DB_PATH.

    sqlite3.Row allows database columns to be accessed
    using their column names.
    """

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==================================================
# 5. DATABASE DEPENDENCY
# ==================================================

def get_db():
    """
    Provide a database connection to FastAPI endpoints.

    The connection is created before the endpoint executes
    and automatically closed after the request finishes.
    """

    connection = get_connection()

    try:
        yield connection

    finally:
        connection.close()


# ==================================================
# 6. DATABASE TABLE INITIALIZATION
# ==================================================

def create_table():
    """
    Create the users table if it does not already exist.

    The email column has a UNIQUE constraint to prevent
    duplicate email addresses.
    """

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)

        connection.commit()

    finally:
        connection.close()


# ==================================================
# 7. APPLICATION LIFESPAN
# ==================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize the database when the application starts.

    FastAPI executes the code before yield during startup.

    Code after yield executes during application shutdown.
    """

    # Create the database table before accepting requests.
    create_table()

    yield

    # Application shutdown logic can be added here later.


# Create the FastAPI application with lifespan management.
app = FastAPI(lifespan=lifespan)


# ==================================================
# 8. CREATE USER API
# ==================================================

@app.post(
    "/users",
    status_code=201,
    response_model=UserResponse
)
def create_user(
    user: UserCreate,
    db=Depends(get_db)
):
    """
    Create a new user and return the persisted user details.

    Returns:
        201: User created successfully.
        409: Email already exists.
        422: Request validation failed.
    """

    try:
        # Insert the validated user data into the database.
        cursor = db.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (user.name, user.email)
        )

        # Commit the transaction to persist the new user.
        db.commit()

        # Retrieve the automatically generated user ID.
        user_id = cursor.lastrowid

        # Fetch the newly created user record.
        result = db.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        # Convert the SQLite row into a dictionary.
        # FastAPI validates it against UserResponse.
        return dict(result)

    except sqlite3.IntegrityError as exc:
        # Handle database constraint violations.
        db.rollback()

        # Convert the database error into an HTTP conflict response.
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        ) from exc


# ==================================================
# 9. GET USER API
# ==================================================

@app.get(
    "/users/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,
    db=Depends(get_db)
):
    """
    Retrieve a user by their unique ID.

    FastAPI validates user_id as an integer before
    executing this endpoint.

    Returns:
        200: User found successfully.
        404: User does not exist.
        422: user_id is not a valid integer.
    """

    # Retrieve the user matching the supplied ID.
    result = db.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    # Return HTTP 404 when no matching user exists.
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Convert the database row into a dictionary.
    # FastAPI validates the response using UserResponse.
    return dict(result)