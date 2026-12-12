def test_root_endpoint_points_to_api_docs(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"] == {
        "docs": "/docs",
        "health": "/api/v1/health",
        "api_base": "/api/v1",
    }


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "message": "Service is healthy",
        "data": {"status": "ok"},
    }
