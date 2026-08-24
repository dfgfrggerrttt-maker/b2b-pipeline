"""Full pipeline integration test"""


def get_admin_token(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@b2b-pipeline.com", "password": "Admin@123!"}
    )
    return response.json()["access_token"]


def test_complete_pipeline(client, db_session):
    token = get_admin_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    countries = client.get("/api/v1/countries", headers=headers).json()
    saudi = next(c for c in countries if c["code"] == "SA")
    
    company_response = client.post(
        "/api/v1/companies",
        headers=headers,
        json={
            "name": "Integration Test Clinic",
            "country_id": saudi["id"],
            "city": "Riyadh",
            "phone": "+966501234567",
            "email": "clinic@test.com"
        }
    )
    assert company_response.status_code == 201
    company_id = company_response.json()["id"]
    
    audit_response = client.post(
        "/api/v1/audits/run",
        headers=headers,
        json={"company_id": company_id}
    )
    assert audit_response.status_code == 200
    
    lead_response = client.post(
        "/api/v1/leads",
        headers=headers,
        json={"company_id": company_id, "title": "Test"}
    )
    assert lead_response.status_code == 201
    lead_id = lead_response.json()["id"]
    
    process_response = client.post(
        f"/api/v1/leads/{lead_id}/process",
        headers=headers
    )
    assert process_response.status_code == 200
    
    demo_response = client.post(
        "/api/v1/demos",
        headers=headers,
        json={"lead_id": lead_id, "title": "Demo"}
    )
    assert demo_response.status_code == 201
    
    proposal_response = client.post(
        "/api/v1/proposals",
        headers=headers,
        json={"lead_id": lead_id, "title": "Proposal", "setup_price": 1500}
    )
    assert proposal_response.status_code == 201
    proposal_id = proposal_response.json()["id"]
    
    send_response = client.post(
        f"/api/v1/proposals/{proposal_id}/send",
        headers=headers
    )
    assert send_response.status_code == 200
    
    accept_response = client.post(
        f"/api/v1/proposals/{proposal_id}/accept",
        headers=headers
    )
    assert accept_response.status_code == 200
    
    convert_response = client.post(
        f"/api/v1/clients/{lead_id}/convert?proposal_id={proposal_id}",
        headers=headers
    )
    assert convert_response.status_code == 200
