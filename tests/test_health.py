from app.core.config import Settings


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


def test_settings_uses_tmp_sqlite_on_vercel(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    settings = Settings(_env_file=None)
    assert settings.database_url == "sqlite:////tmp/training_module.db"
