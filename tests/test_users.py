def test_list_seeded_users(client):
    response = client.get("/api/v1/users")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert len(body["data"]) == 3
    assert {user["username"] for user in body["data"]} == {"alex", "jordan", "sam"}


def test_user_crud_lifecycle(client):
    created = client.post(
        "/api/v1/users",
        json={"username": "priya", "email": "priya@example.com"},
    )
    assert created.status_code == 201
    user_id = created.json()["data"]["id"]
    assert created.json()["data"]["username"] == "priya"

    fetched = client.get(f"/api/v1/users/{user_id}")
    assert fetched.status_code == 200
    assert fetched.json()["data"]["email"] == "priya@example.com"

    patched = client.patch(
        f"/api/v1/users/{user_id}",
        json={"email": "priya.updated@example.com"},
    )
    assert patched.status_code == 200
    assert patched.json()["data"]["email"] == "priya.updated@example.com"
    assert patched.json()["data"]["username"] == "priya"

    replaced = client.put(
        f"/api/v1/users/{user_id}",
        json={"username": "priya_v2", "email": "priya2@example.com"},
    )
    assert replaced.status_code == 200
    assert replaced.json()["data"]["username"] == "priya_v2"

    deleted = client.delete(f"/api/v1/users/{user_id}")
    assert deleted.status_code == 200
    assert deleted.json()["data"]["id"] == user_id
    assert client.get(f"/api/v1/users/{user_id}").status_code == 404


def test_user_duplicate_and_missing_errors(client):
    duplicate = client.post(
        "/api/v1/users",
        json={"username": "alex", "email": "unique@example.com"},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "USER_ALREADY_EXISTS"

    assert client.get("/api/v1/users/999").status_code == 404
    assert client.patch("/api/v1/users/999", json={"username": "nobody"}).status_code == 404
    assert client.delete("/api/v1/users/999").status_code == 404
