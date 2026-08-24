"""Lead tests"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def create_test_company(client, token):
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
    return response.json()["id"]


def test_create_lead(client, db_session):
    token = get_admin_token(client)
    company_id = create_test_company(client, token)
    
    response = client.post(
        "/api/v1/leads",
        headers={"Authorization": f"Bearer {token}"},
        json={"company_id": company_id, "title": "Test Lead"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["lead_id"].startswith("LEAD-")


def test_process_lead(client, db_session):
    token = get_admin_token(client)
    company_id = create_test_company(client, token)
    
    lead_response = client.post(
        "/api/v1/leads",
        headers={"Authorization": f"Bearer {token}"},
        json={"company_id": company_id, "title": "Test Lead"}
    )
    lead_id = lead_response.json()["id"]
    
    response = client.post(
        f"/api/v1/leads/{lead_id}/process",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "score" in data
