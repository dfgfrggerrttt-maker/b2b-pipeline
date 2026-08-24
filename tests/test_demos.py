"""Demo tests"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def create_test_lead(client, token):
    countries = client.get(
        "/api/v1/countries",
        headers={"Authorization": f"Bearer {token}"}
    ).json()
    saudi = next(c for c in countries if c["code"] == "SA")
    
    company_response = client.post(
        "/api/v1/companies",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Clinic",
            "country_id": saudi["id"],
            "city": "Riyadh",
            "phone": "+966501234567"
        }
    )
    company_id = company_response.json()["id"]
    
    lead_response = client.post(
        "/api/v1/leads",
        headers={"Authorization": f"Bearer {token}"},
        json={"company_id": company_id, "title": "Test Lead"}
    )
    return lead_response.json()["id"]


def test_create_demo(client, db_session):
    token = get_admin_token(client)
    lead_id = create_test_lead(client, token)
    
    response = client.post(
        "/api/v1/demos",
        headers={"Authorization": f"Bearer {token}"},
        json={"lead_id": lead_id, "title": "Test Demo"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["demo_token"].startswith("DEMO-")


def test_public_demo_access(client, db_session):
    token = get_admin_token(client)
    lead_id = create_test_lead(client, token)
    
    demo_response = client.post(
        "/api/v1/demos",
        headers={"Authorization": f"Bearer {token}"},
        json={"lead_id": lead_id, "title": "Public Demo"}
    )
    demo_token = demo_response.json()["demo_token"]
    
    response = client.get(f"/api/v1/demos/public/{demo_token}")
    assert response.status_code == 200
