"""Auth tests"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def test_login(client, db_session):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_login_invalid(client, db_session):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "invalid@example.com", "password": "wrong"}
    )
    assert response.status_code == 401


def test_get_me(client, db_session):
    token = get_admin_token(client)
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
