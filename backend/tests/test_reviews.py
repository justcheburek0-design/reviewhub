"""Tests for review endpoints."""
import pytest


@pytest.mark.asyncio
async def test_create_review(auth_client):
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "John Doe",
        "author_email": "john@example.com",
        "rating": 5,
        "title": "Great product!",
        "content": "Really love using this. Highly recommended.",
        "source": "widget",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["rating"] == 5
    assert data["title"] == "Great product!"


@pytest.mark.asyncio
async def test_list_reviews(auth_client):
    # Create a review first
    await auth_client.post("/api/v1/reviews", json={
        "author_name": "Jane",
        "author_email": "jane@example.com",
        "rating": 4,
        "content": "Good service",
    })
    res = await auth_client.get("/api/v1/reviews")
    assert res.status_code == 200
    data = res.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_filter_reviews_by_rating(auth_client):
    res = await auth_client.get("/api/v1/reviews?rating=5")
    assert res.status_code == 200
    data = res.json()
    for item in data["items"]:
        assert item["rating"] == 5


@pytest.mark.asyncio
async def test_filter_reviews_by_status(auth_client):
    res = await auth_client.get("/api/v1/reviews?status=published")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_get_review_by_id(auth_client):
    create_res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Test",
        "author_email": "test@example.com",
        "rating": 3,
        "content": "Average",
    })
    review_id = create_res.json()["id"]
    res = await auth_client.get(f"/api/v1/reviews/{review_id}")
    assert res.status_code == 200
    assert res.json()["id"] == review_id


@pytest.mark.asyncio
async def test_update_review(auth_client):
    create_res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Update Test",
        "author_email": "update@example.com",
        "rating": 2,
        "content": "Will update",
    })
    review_id = create_res.json()["id"]
    res = await auth_client.patch(f"/api/v1/reviews/{review_id}", json={
        "status": "published",
    })
    assert res.status_code == 200
    assert res.json()["status"] == "published"


@pytest.mark.asyncio
async def test_delete_review(auth_client):
    create_res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Delete Test",
        "author_email": "delete@example.com",
        "rating": 1,
        "content": "To be deleted",
    })
    review_id = create_res.json()["id"]
    res = await auth_client.delete(f"/api/v1/reviews/{review_id}")
    assert res.status_code == 204


@pytest.mark.asyncio
async def test_reply_to_review(auth_client):
    create_res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Reply Test",
        "author_email": "reply@example.com",
        "rating": 4,
        "content": "Nice product",
    })
    review_id = create_res.json()["id"]
    res = await auth_client.post(f"/api/v1/reviews/{review_id}/reply", json={
        "content": "Thank you for your review!",
    })
    assert res.status_code == 201


@pytest.mark.asyncio
async def test_bulk_import_reviews(auth_client):
    res = await auth_client.post("/api/v1/reviews/bulk-import", json={
        "reviews": [
            {"author_name": "Bulk 1", "rating": 5, "content": "Great!"},
            {"author_name": "Bulk 2", "rating": 4, "content": "Good!"},
            {"author_name": "Bulk 3", "rating": 3, "content": "OK"},
        ]
    })
    assert res.status_code == 201
    assert res.json()["imported"] == 3


@pytest.mark.asyncio
async def test_review_not_found(auth_client):
    res = await auth_client.get("/api/v1/reviews/99999")
    assert res.status_code == 404
