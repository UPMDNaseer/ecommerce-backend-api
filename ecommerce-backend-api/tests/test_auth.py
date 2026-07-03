def test_signup(client):
    response = client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Jane Doe", "email": "jane@example.com", "password": "secret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "jane@example.com"
    assert data["role"] == "customer"


def test_signup_duplicate_email(client):
    client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Jane Doe", "email": "jane@example.com", "password": "secret123"},
    )
    response = client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Jane Doe 2", "email": "jane@example.com", "password": "secret123"},
    )
    assert response.status_code == 400


def test_login_success(client):
    client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Jane Doe", "email": "jane@example.com", "password": "secret123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "jane@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Jane Doe", "email": "jane@example.com", "password": "secret123"},
    )
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "jane@example.com", "password": "wrongpass"},
    )
    assert response.status_code == 401
