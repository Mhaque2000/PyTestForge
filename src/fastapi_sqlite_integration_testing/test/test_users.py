
import sqlite3

import pytest

from fastapi.testclient import TestClient

from ..app import main
from ..app.main import get_connection
from ..test_data.user_payloads import INVALID_USER_PAYLOADS


# ==================================================
# DATABASE TEST HELPERS
# ==================================================

def get_user_count():
    """
    Return the total number of users in the current test database.

    Used to verify database state and ensure invalid requests
    do not create records.
    """

    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        return result[0]

    finally:
        connection.close()


# ==================================================
# CREATE USER AND DATABASE PERSISTENCE
# ==================================================

@pytest.mark.integration
def test_create_user_and_verify_database(client):
    payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }

    # Send a JSON request to create a new user.
    response = client.post("/users", json=payload)

    # Verify successful resource creation.
    assert response.status_code == 201

    response_data = response.json()

    assert response_data["name"] == "Amit"
    assert response_data["email"] == "amit@example.com"

    # Verify that the API persisted the user in SQLite.
    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (response_data["id"],)
        ).fetchone()

        assert result is not None
        assert result["name"] == "Amit"
        assert result["email"] == "amit@example.com"

    finally:
        connection.close()


# ==================================================
# GET USER TESTS
# ==================================================

@pytest.mark.smoke
def test_get_user(client):
    # Create a user first to obtain a valid ID.
    payload = {
        "name": "Asif",
        "email": "asif@example.com"
    }

    create_response = client.post("/users", json=payload)

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    # Retrieve the newly created user.
    response = client.get(f"/users/{user_id}")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == user_id
    assert response_data["name"] == "Asif"
    assert response_data["email"] == "asif@example.com"


@pytest.mark.regression
def test_user_not_found(client):
    # A valid integer ID with no matching database record.
    response = client.get("/users/404")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.regression
def test_get_user_with_non_integer_id(client):
    # Send a request with a non-integer user ID.
    response = client.get("/users/abc")

    # FastAPI should reject the invalid path parameter.
    assert response.status_code == 422

    error_details = response.json()["detail"]

    # Verify that the error belongs to the user_id path parameter.
    assert any(
        error["loc"] == ["path", "user_id"]
        and error["type"] == "int_parsing"
        for error in error_details
    )


# ==================================================
# DATABASE ISOLATION
# ==================================================

def test_create_user(client):
    # Insert data into this test's temporary database.
    response = client.post(
        "/users",
        json={
            "name": "Amit",
            "email": "amit@example.com"
        }
    )

    assert response.status_code == 201


def test_database_is_empty_again(client):
    # Verify that each test starts with an isolated database.
    assert get_user_count() == 0


# ==================================================
# REQUEST VALIDATION TESTS
# ==================================================

def test_create_user_without_email(client):
    response = client.post(
        "/users",
        json={"name": "Test-user-01"}
    )

    assert response.status_code == 422

    # Invalid input must not create a database record.
    assert get_user_count() == 0


def test_create_user_with_invalid_email(client):
    response = client.post(
        "/users",
        json={
            "name": "Test-user-02",
            "email": "abc"
        }
    )

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_invalid_name(client):
    response = client.post(
        "/users",
        json={
            "name": 123,
            "email": "abc@gmail.com"
        }
    )

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_empty_name(client):
    response = client.post(
        "/users",
        json={
            "name": "",
            "email": "abc@gmail.com"
        }
    )

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_extra_field(client):
    response = client.post(
        "/users",
        json={
            "name": "abc",
            "email": "abc@gmail.com",
            "extra": "extra"
        }
    )

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_name_only_whitespaces(client):
    response = client.post(
        "/users",
        json={
            "name": "    ",
            "email": "riya@gmail.com"
        }
    )

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_valid_name(client):
    response = client.post(
        "/users",
        json={
            "name": "Amit",
            "email": "amit@example.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Amit"
    assert get_user_count() == 1


def test_create_user_trims_name(client):
    response = client.post(
        "/users",
        json={
            "name": "  Amit  ",
            "email": "amit@example.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Amit"


# ==================================================
# RESPONSE SCHEMA VALIDATION
# ==================================================

def test_create_user_response_schema(client):
    payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 201

    # Verify that the API returns JSON.
    assert response.headers["content-type"].startswith(
        "application/json"
    )

    response_data = response.json()

    # Verify the exact response schema and field values.
    assert set(response_data.keys()) == {"id", "name", "email"}

    assert isinstance(response_data["id"], int)
    assert response_data["name"] == "Amit"
    assert response_data["email"] == "amit@example.com"


# ==================================================
# TEST DATABASE VERIFICATION
# ==================================================

def test_create_user_uses_test_database(client):
    response = client.post(
        "/users",
        json={
            "name": "Riya",
            "email": "riya@gmail.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Riya"

    # Verify that the API persisted the user in the test database.
    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            ("riya@gmail.com",)
        ).fetchone()

        assert result is not None
        assert result["name"] == "Riya"

    finally:
        connection.close()


# ==================================================
# DATABASE CONSTRAINT TESTS
# ==================================================

def test_database_rejects_duplicate_email(client):
    connection = get_connection()

    try:
        # Insert the first user successfully.
        connection.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            ("Amit", "amit@example.com")
        )
        connection.commit()

        # Verify that the database rejects a duplicate email.
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                ("Rahul", "amit@example.com")
            )

        # Verify that the failed insertion did not add another user.
        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        assert result[0] == 1

    finally:
        connection.close()


def test_create_user_with_duplicate_email(client):
    # First request: create a user successfully.
    first_payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }

    first_response = client.post(
        "/users",
        json=first_payload
    )

    assert first_response.status_code == 201

    # Second request: attempt to reuse the same email.
    second_payload = {
        "name": "Rahul",
        "email": "amit@example.com"
    }

    second_response = client.post(
        "/users",
        json=second_payload
    )

    # Verify that the API returns HTTP 409 Conflict.
    assert second_response.status_code == 409

    # Verify the duplicate-email error response.
    assert second_response.json()["detail"] == "Email already exists"

    # Verify that only one user exists in the database.
    assert get_user_count() == 1


# ==================================================
# PARAMETRIZED REQUEST VALIDATION
# ==================================================

@pytest.mark.parametrize(
    "payload, expected_status, expected_field, expected_error_type",
    [
        (case[0], case[1], case[3], case[4])
        for case in INVALID_USER_PAYLOADS
    ],
    ids=[
        case[2]
        for case in INVALID_USER_PAYLOADS
    ]
)
def test_invalid_user_payloads_parametrized(
    client,
    payload,
    expected_status,
    expected_field,
    expected_error_type
):
    """
    Verify that invalid user payloads return the expected
    HTTP status and field-specific validation error.

    Also verify that rejected requests do not modify the database.
    """

    # Send the invalid payload as a JSON request.
    response = client.post("/users", json=payload)

    # Verify the response content type and HTTP status.
    assert response.headers["content-type"].startswith("application/json")
    assert response.status_code == expected_status

    # Extract and validate the response's error details.
    error_details = response.json()["detail"]

    assert isinstance(error_details, list)
    assert error_details

    # Verify that at least one error matches both the expected
    # field and the expected validation error category.
    assert any(
        expected_field in error["loc"]
        and error["type"] == expected_error_type
        for error in error_details
    )

    # Ensure invalid requests do not create database records.
    assert get_user_count() == 0


# ==================================================
# BOUNDARY VALUE TESTS
# ==================================================

def test_create_user_with_100_character_name(client):
    # Exactly 100 characters should be accepted.
    name = "A" * 100

    response = client.post(
        "/users",
        json={
            "name": name,
            "email": "boundary100@example.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == name
    assert get_user_count() == 1


def test_create_user_with_101_character_name(client):
    # 101 characters should be rejected.
    name = "A" * 101

    response = client.post(
        "/users",
        json={
            "name": name,
            "email": "boundary101@example.com"
        }
    )

    assert response.status_code == 422

    error_details = response.json()["detail"]

    # Verify that the name field failed its maximum-length validation.
    assert any(
        error["loc"] == ["body", "name"]
        and error["type"] == "string_too_long"
        for error in error_details
    )

    assert get_user_count() == 0

@pytest.mark.parametrize(
    "user_id, expected_status",
    [
        (0, 404),
        (-1, 404),
        (999, 404)
    ],
    ids=[
        "zero-user-id",
        "negative-user-id",
        "non-existing-user-id"
    ]
)
def test_get_user_with_non_existing_ids(
    client,
    user_id,
    expected_status
):
    response = client.get(f"/users/{user_id}")
    assert response.status_code==expected_status
    assert response.json()["detail"]=="User not found"

def test_delete_user(client):
    # Create a user
    payload = {
        "name": "Delete Tester",
        "email": "delete.tester@example.com"
    }

    create_response = client.post("/users", json=payload)
    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    # Delete the user
    delete_response = client.delete(f"/users/{user_id}")
    assert delete_response.status_code == 204

    # Verify the user no longer exists
    get_response = client.get(f"/users/{user_id}")
    assert get_response.status_code == 404

def test_delete_nonexistent_user(client):
    response = client.delete("/users/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"