from ..app.main import get_connection
# --------------------------------------------------
# DATABASE TEST HELPER
# --------------------------------------------------
def get_user_count():
    # Open a separate connection to verify the actual
    # database state, rather than relying only on the API response.
    connection = get_connection()
    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        return result[0]

    finally:
        # Always close the database connection.
        connection.close()


# --------------------------------------------------
# CREATE USER AND VERIFY DATABASE PERSISTENCE
# --------------------------------------------------

def test_create_user_and_verify_database(client):
    payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }

    # json= converts the Python dictionary into JSON,
    # sends it as the HTTP request body, and sets
    # Content-Type: application/json.
    response = client.post("/users", json=payload)

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["name"] == "Amit"
    assert response_data["email"] == "amit@example.com"

    # Verify that the API actually saved the user
    # in the database.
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


# --------------------------------------------------
# GET USER
# --------------------------------------------------

def test_get_user(client):
    payload = {
        "name": "Asif",
        "email": "asif@example.com"
    }

    # First create a user so we have a valid user ID.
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


# --------------------------------------------------
# USER NOT FOUND
# --------------------------------------------------

def test_user_not_found(client):
    response = client.get("/users/404")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


# --------------------------------------------------
# DATABASE ISOLATION
# --------------------------------------------------

def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Amit",
            "email": "amit@example.com"
        }
    )

    assert response.status_code == 201


def test_database_is_empty_again(client):
    # Each test receives a fresh temporary database.
    # Therefore, data inserted by test_create_user
    # must not appear in this test.
    assert get_user_count() == 0


# --------------------------------------------------
# REQUEST VALIDATION TESTS
# --------------------------------------------------

def test_create_user_without_email(client):
    payload = {
        "name": "Test-user-01"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_invalid_email(client):
    payload = {
        "name": "Test-user-02",
        "email": "abc"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_invalid_name(client):
    payload = {
        "name": 123,
        "email": "abc@gmail.com"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_empty_name(client):
    payload = {
        "name": "",
        "email": "abc@gmail.com"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    assert get_user_count() == 0


def test_create_user_with_extra_field(client):
    payload = {
        "name": "abc",
        "email": "abc@gmail.com",
        "extra": "extra"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    assert get_user_count() == 0


# --------------------------------------------------
# RESPONSE SCHEMA VALIDATION
# --------------------------------------------------

def test_create_user_response_schema(client):
    payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 201

    response_data = response.json()

    # Verify the exact response structure.
    assert set(response_data.keys()) == {
        "id",
        "name",
        "email"
    }

    # Verify response values.
    assert isinstance(response_data["id"], int)
    assert response_data["name"] == "Amit"
    assert response_data["email"] == "amit@example.com"

    # Sensitive fields must not be exposed.
    assert "password" not in response_data
