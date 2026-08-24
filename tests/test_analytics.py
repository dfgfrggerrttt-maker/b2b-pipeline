"""Analytics tests"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def test_get_dashboard(client, db_session):
    token = get_admin_token(client)
    response = client.get(
        "/api/v1/analytics/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "kpis" in data
