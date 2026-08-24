"""Company tests"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def test_list_companies(client, db_session):
    token = get_admin_token(client)
    response = client.get(
        "/api/v1/companies",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "items" in data


def test_create_company(client, db_session):
    token = get_admin_token(client)
    countries = client.get(
        "/api/v1/countries",
        headers={"Authorization": f"Bearer {token}"}
    ).json()
    saudi = next(c for c in countries if c["code"] == "SA")
    
    response = client.post(
        "/api/v1/companies",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Clinic",
            "country_id": saudi["id"],
            "city": "Riyadh",
            "phone": "+966501234567"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Clinic"
