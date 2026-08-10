def test_create_bookmark(client):
    response = client.post("/api/bookmarks", json={"article_id": "bookmark-001"})

    assert response.status_code == 201
    payload = response.json()
    assert payload["article_id"] == "bookmark-001"
    assert "id" in payload


def test_create_duplicate_bookmark_returns_409(client):
    client.post("/api/bookmarks", json={"article_id": "bookmark-dup"})
    response = client.post("/api/bookmarks", json={"article_id": "bookmark-dup"})

    assert response.status_code == 409


def test_get_all_bookmarks(client):
    client.post("/api/bookmarks", json={"article_id": "bookmark-list"})
    response = client.get("/api/bookmarks")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_bookmark(client):
    created = client.post("/api/bookmarks", json={"article_id": "bookmark-old"}).json()
    response = client.put(f"/api/bookmarks/{created['id']}", json={"article_id": "bookmark-new"})

    assert response.status_code == 200
    assert response.json()["article_id"] == "bookmark-new"


def test_delete_bookmark(client):
    created = client.post("/api/bookmarks", json={"article_id": "bookmark-delete"}).json()
    response = client.delete(f"/api/bookmarks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["message"] == "Bookmark deleted successfully"
