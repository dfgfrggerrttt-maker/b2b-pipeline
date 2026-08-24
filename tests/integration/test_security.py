"""Security integration tests"""


def test_invalid_token(client, db_session):
    response = client.get(
        "/api/v1/users",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code in [401, 403]


def test_unauthorized_access(client, db_session):
    response = client.get("/api/v1/users")
    assert response.status_code in [401, 403]


def test_password_policy(client, db_session):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "weak@example.com", "password": "weak", "full_name": "Weak"}
    )
    assert response.status_code == 422
