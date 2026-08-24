"""Health tests"""


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_detailed_health(client):
    response = client.get("/api/v1/health/detailed")
    assert response.status_code == 200
