from fastapi.testclient import TestClient
from ..app.main import get_connection
# Uvicorn runs your backend server. TestClient tests your
# backend without needing to start that server.
# In tests/test_users.py, remove your global client = TestClient(app).
# client = TestClient(app=app)

def test_create_user_and_verify_database(client):
    payload = {
        "name": "Amit",
        "email": "amit@example.com"
    }
    response = client.post("/users", json=payload)
    assert response.status_code==201
    response_data = response.json()
    assert response_data["name"]=="Amit"
    assert response_data["email"]=="amit@example.com"
    connection = get_connection()
    result = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (response_data["id"],)
    ).fetchone()
    connection.close()
    assert result is not None
    assert result["name"]=="Amit"
    assert result["email"]=="amit@example.com"

def test_get_user(client):
    payload = {
        "name": "Asif",
        "email": "asif@example.com"
    }
    response = client.post("/users", json=payload)
    assert response.status_code==201
    user_id = response.json()["id"]
    response = client.get(f"/users/{user_id}")
    assert response.status_code==200
    response_data = response.json()
    assert response_data["name"]=="Asif"
    assert response_data["email"]=="asif@example.com"

def test_user_not_found(client):
    response = client.get("/users/404")
    assert response.status_code==404
    assert response.json()["detail"]=="User not found"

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
    connection = get_connection()
    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()
        assert result[0] == 0
    finally:
        connection.close()