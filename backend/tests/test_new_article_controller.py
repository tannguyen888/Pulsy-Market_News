def _payload(article_id: str) -> dict:
    return {
        "article_id": article_id,
        "title": f"Title {article_id}",
        "content": "Article content",
        "summary": "Article summary",
        "source": "Reuters",
        "category": "Market",
        "source_url": f"https://example.com/{article_id}",
        "image_url": f"https://example.com/{article_id}.jpg",
        "priority": 1,
    }


def test_create_new_article(client):
    response = client.post("/api/newArticles", json=_payload("article-001"))

    assert response.status_code == 201
    payload = response.json()
    assert payload["article_id"] == "article-001"
    assert "id" in payload


def test_create_duplicate_new_article_returns_409(client):
    client.post("/api/newArticles", json=_payload("article-dup"))
    response = client.post("/api/newArticles", json=_payload("article-dup"))

    assert response.status_code == 409


def test_get_all_new_articles(client):
    client.post("/api/newArticles", json=_payload("article-list"))
    response = client.get("/api/newArticles")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_new_article(client):
    created = client.post("/api/newArticles", json=_payload("article-update")).json()
    response = client.put(
        f"/api/newArticles/{created['id']}",
        json={"title": "Updated title", "priority": 2},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Updated title"
    assert body["priority"] == 2


def test_delete_new_article(client):
    created = client.post("/api/newArticles", json=_payload("article-delete")).json()
    response = client.delete(f"/api/newArticles/{created['id']}")

    assert response.status_code == 200
    assert response.json()["message"] == "Article deleted successfully"
