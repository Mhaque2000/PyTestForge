
import uuid
import pytest
import httpx


# Base URL of the FastAPI application running inside Docker.
BASE_URL = "http://localhost:8000"


@pytest.fixture
def docker_api():
    """
    SETUP:
    Create a reusable HTTPX client connected to the Docker API.

    YIELD:
    Provide the client to the test function.

    TEARDOWN:
    Close the HTTPX client after the test finishes,
    even if an assertion fails.
    """
    with httpx.Client(base_url=BASE_URL, timeout=10) as client:
        yield client


def test_docker_api_is_running(docker_api):
    """
    Verify that the FastAPI application is reachable
    through the Docker container's exposed port.
    """

    # Send GET request to the Swagger documentation endpoint.
    response = docker_api.get("/docs")

    # Verify that the application is responding successfully.
    assert response.status_code == 200


def test_docker_api_returns_404_for_missing_user(docker_api):
    """
    Verify that requesting a user that doesn't exist
    returns the expected 404 response.
    """

    # Request a user ID that should not exist.
    response = docker_api.get("/users/999999")

    # Verify the HTTP status code.
    assert response.status_code == 404

    # Verify the API's error message.
    assert response.json()["detail"] == "User not found"

def test_docker_create_and_get_user(docker_api):
    unique_email = f"docker-{uuid.uuid4().hex[:10]}@example.com"

    payload = {
        "name": "Docker Tester",
        "email": unique_email
    }

    user_id = None

    try:
        # Create user
        create_response = docker_api.post(
            "/users",
            json=payload
        )

        assert create_response.status_code == 201

        created_user = create_response.json()
        user_id = created_user["id"]

        # Verify user
        get_response = docker_api.get(f"/users/{user_id}")

        assert get_response.status_code == 200
        assert get_response.json()["email"] == unique_email

    finally:
        # Cleanup runs even if an assertion fails
        if user_id is not None:
            delete_response = docker_api.delete(
                f"/users/{user_id}"
            )

            assert delete_response.status_code == 204