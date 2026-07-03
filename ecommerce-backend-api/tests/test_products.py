def get_admin_token(client):
    """Helper: create a user, promote to admin directly in DB, then login."""
    from app.db.session import SessionLocal  # not used; kept for clarity
    client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Admin User", "email": "admin@example.com", "password": "adminpass"},
    )
    # Promote via dependency-overridden session used by the client fixture
    from app.main import app
    from app.db.session import get_db
    from app.models.user import User, UserRole

    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    user = db.query(User).filter(User.email == "admin@example.com").first()
    user.role = UserRole.admin
    db.commit()

    response = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@example.com", "password": "adminpass"},
    )
    return response.json()["access_token"]


def test_list_products_empty(client):
    response = client.get("/api/v1/products/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_product_requires_admin(client):
    client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Regular User", "email": "user@example.com", "password": "userpass"},
    )
    login = client.post(
        "/api/v1/auth/login",
        data={"username": "user@example.com", "password": "userpass"},
    )
    token = login.json()["access_token"]

    response = client.post(
        "/api/v1/products/",
        json={"name": "Test Product", "price": 9.99, "stock_quantity": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_create_and_get_product_as_admin(client):
    token = get_admin_token(client)

    create_response = client.post(
        "/api/v1/products/",
        json={"name": "Wireless Mouse", "price": 19.99, "stock_quantity": 50},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]

    get_response = client.get(f"/api/v1/products/{product_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Wireless Mouse"
