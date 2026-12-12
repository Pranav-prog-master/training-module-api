def test_list_seeded_lessons(client):
    response = client.get("/api/v1/lessons")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert len(body["data"]) == 3
    assert body["data"][0]["title"] == "Workplace Safety"


def test_lesson_status_is_false_before_completion(client):
    response = client.get("/api/v1/users/1/lessons/1")

    assert response.status_code == 200
    assert response.json()["data"] == {
        "user_id": 1,
        "lesson_id": 1,
        "completed": False,
        "completion": None,
    }


def test_lesson_status_rejects_unknown_user_or_lesson(client):
    assert client.get("/api/v1/users/999/lessons/1").status_code == 404
    assert client.get("/api/v1/users/1/lessons/999").status_code == 404


def test_lesson_status_rejects_non_positive_path_ids(client):
    assert client.get("/api/v1/users/0/lessons/1").status_code == 422
    assert client.get("/api/v1/users/1/lessons/0").status_code == 422


def test_lesson_crud_lifecycle(client):
    created = client.post(
        "/api/v1/lessons",
        json={
            "title": "API Fundamentals",
            "description": "Learn REST methods and status codes.",
        },
    )
    assert created.status_code == 201
    lesson_id = created.json()["data"]["id"]
    assert created.json()["data"]["title"] == "API Fundamentals"

    fetched = client.get(f"/api/v1/lessons/{lesson_id}")
    assert fetched.status_code == 200
    assert fetched.json()["data"]["description"] == "Learn REST methods and status codes."

    patched = client.patch(
        f"/api/v1/lessons/{lesson_id}",
        json={"description": "Updated REST API description."},
    )
    assert patched.status_code == 200
    assert patched.json()["data"]["title"] == "API Fundamentals"
    assert patched.json()["data"]["description"] == "Updated REST API description."

    replaced = client.put(
        f"/api/v1/lessons/{lesson_id}",
        json={"title": "REST APIs", "description": "Full replacement."},
    )
    assert replaced.status_code == 200
    assert replaced.json()["data"]["title"] == "REST APIs"

    deleted = client.delete(f"/api/v1/lessons/{lesson_id}")
    assert deleted.status_code == 200
    assert deleted.json()["data"]["id"] == lesson_id
    assert client.get(f"/api/v1/lessons/{lesson_id}").status_code == 404


def test_lesson_duplicate_and_missing_errors(client):
    duplicate = client.post(
        "/api/v1/lessons",
        json={"title": "Workplace Safety", "description": "Duplicate title."},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "LESSON_ALREADY_EXISTS"

    assert client.get("/api/v1/lessons/999").status_code == 404
    assert client.patch("/api/v1/lessons/999", json={"title": "Missing"}).status_code == 404
    assert client.delete("/api/v1/lessons/999").status_code == 404
