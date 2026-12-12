from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_complete_lesson(client):
    response = client.post(
        "/api/v1/completions", json={"user_id": 1, "lesson_id": 1}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["success"] is True
    assert body["message"] == "Lesson completed successfully"
    assert body["data"]["user_id"] == 1
    assert body["data"]["lesson_id"] == 1
    assert body["data"]["id"] > 0
    assert body["data"]["completed_at"]


def test_unknown_user_is_rejected(client):
    response = client.post(
        "/api/v1/completions", json={"user_id": 999, "lesson_id": 1}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "USER_NOT_FOUND"


def test_unknown_lesson_is_rejected(client):
    response = client.post(
        "/api/v1/completions", json={"user_id": 1, "lesson_id": 999}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "LESSON_NOT_FOUND"


def test_missing_fields_return_controlled_validation_error(client):
    response = client.post("/api/v1/completions", json={"user_id": 1})

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["details"]


def test_non_positive_and_non_integer_ids_are_rejected(client):
    for payload in (
        {"user_id": 0, "lesson_id": 1},
        {"user_id": -1, "lesson_id": 1},
        {"user_id": "not-an-id", "lesson_id": 1},
    ):
        response = client.post("/api/v1/completions", json=payload)
        assert response.status_code == 422


def test_duplicate_completion_is_idempotent(client):
    payload = {"user_id": 1, "lesson_id": 1}
    first = client.post("/api/v1/completions", json=payload)
    second = client.post("/api/v1/completions", json=payload)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["message"] == "Lesson was already completed"
    assert second.json()["data"] == first.json()["data"]
    assert len(client.get("/api/v1/users/1/completions").json()["data"]) == 1


def test_different_users_have_independent_completions(client):
    for user_id in (1, 2):
        response = client.post(
            "/api/v1/completions",
            json={"user_id": user_id, "lesson_id": 1},
        )
        assert response.status_code == 201

    first_user = client.get("/api/v1/users/1/completions").json()["data"]
    second_user = client.get("/api/v1/users/2/completions").json()["data"]
    assert len(first_user) == 1
    assert len(second_user) == 1
    assert first_user[0]["id"] != second_user[0]["id"]


def test_list_user_completions_and_status(client):
    client.post("/api/v1/completions", json={"user_id": 1, "lesson_id": 1})

    response = client.get("/api/v1/users/1/completions")
    status_response = client.get("/api/v1/users/1/lessons/1")

    assert response.status_code == 200
    assert len(response.json()["data"]) == 1
    assert status_response.json()["data"]["completed"] is True
    assert status_response.json()["data"]["completion"]["lesson_id"] == 1


def test_completions_for_unknown_user_return_404(client):
    response = client.get("/api/v1/users/999/completions")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "USER_NOT_FOUND"


def test_completion_persists_across_app_restarts(tmp_path):
    database_path = tmp_path / "persistent-test.db"
    database_url = f"sqlite:///{database_path.as_posix()}"

    first_app = create_app(Settings(database_url=database_url))
    with TestClient(first_app) as first_client:
        created = first_client.post(
            "/api/v1/completions", json={"user_id": 1, "lesson_id": 2}
        )
        completion_id = created.json()["data"]["id"]

    second_app = create_app(Settings(database_url=database_url))
    with TestClient(second_app) as second_client:
        response = second_client.get("/api/v1/users/1/completions")
        assert response.status_code == 200
        assert response.json()["data"][0]["id"] == completion_id


def test_delete_completion_by_id_and_by_user_lesson(client):
    first = client.post("/api/v1/completions", json={"user_id": 1, "lesson_id": 1})
    first_id = first.json()["data"]["id"]

    deleted_by_id = client.delete(f"/api/v1/completions/{first_id}")
    assert deleted_by_id.status_code == 200
    assert deleted_by_id.json()["data"]["id"] == first_id
    assert client.delete(f"/api/v1/completions/{first_id}").status_code == 404

    second = client.post("/api/v1/completions", json={"user_id": 1, "lesson_id": 2})
    second_id = second.json()["data"]["id"]

    deleted_by_pair = client.delete("/api/v1/users/1/lessons/2")
    assert deleted_by_pair.status_code == 200
    assert deleted_by_pair.json()["data"]["id"] == second_id
    assert client.get("/api/v1/users/1/lessons/2").json()["data"]["completed"] is False
    assert client.delete("/api/v1/users/1/lessons/2").status_code == 404
