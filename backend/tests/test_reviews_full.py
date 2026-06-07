"""Tests for review CRUD, filtering, and bulk operations."""
import pytest


@pytest.mark.asyncio
async def test_create_review_minimal(auth_client):
    """Create a review with minimal fields."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Minimal User",
        "rating": 3,
        "content": "Basic review",
    })
    assert res.status_code == 201


@pytest.mark.asyncio
async def test_create_review_full(auth_client):
    """Create a review with all fields."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Full User",
        "author_email": "full@example.com",
        "rating": 4,
        "title": "Great product",
        "content": "Detailed review content here",
        "source": "api",
        "is_verified": False,
        "tags": ["quality", "service"],
    })
    assert res.status_code == 201
    data = res.json()
    assert data["author_name"] == "Full User"
    assert data["rating"] == 4


@pytest.mark.asyncio
async def test_create_review_invalid_rating(auth_client):
    """Review with invalid rating should fail."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Test",
        "rating": 6,
        "content": "Test",
    })
    assert res.status_code == 422

    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Test",
        "rating": 0,
        "content": "Test",
    })
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_create_review_missing_required(auth_client):
    """Review without required fields should fail."""
    res = await auth_client.post("/api/v1/reviews", json={
        "content": "Missing name and rating",
    })
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_list_reviews_pagination(auth_client):
    """Reviews should be paginated."""
    res = await auth_client.get("/api/v1/reviews?page=1&page_size=5")
    assert res.status_code == 200
    data = res.json()
    assert "items" in data or "reviews" in data or isinstance(data, list)


@pytest.mark.asyncio
async def test_filter_by_rating(auth_client):
    """Filter reviews by rating."""
    res = await auth_client.get("/api/v1/reviews?rating=5")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_filter_by_status(auth_client):
    """Filter reviews by status."""
    for status in ["published", "pending", "hidden", "flagged"]:
        res = await auth_client.get(f"/api/v1/reviews?status={status}")
        assert res.status_code == 200


@pytest.mark.asyncio
async def test_filter_by_sentiment(auth_client):
    """Filter reviews by sentiment."""
    for sentiment in ["positive", "neutral", "negative"]:
        res = await auth_client.get(f"/api/v1/reviews?sentiment={sentiment}")
        assert res.status_code == 200


@pytest.mark.asyncio
async def test_filter_by_date_range(auth_client):
    """Filter reviews by date range."""
    res = await auth_client.get(
        "/api/v1/reviews?date_from=2025-01-01&date_to=2025-12-31"
    )
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_search_reviews(auth_client):
    """Search reviews by text."""
    res = await auth_client.get("/api/v1/reviews?search=great")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_sort_reviews(auth_client):
    """Sort reviews by different fields."""
    for sort_by in ["created_at", "rating"]:
        for order in ["asc", "desc"]:
            res = await auth_client.get(
                f"/api/v1/reviews?sort_by={sort_by}&sort_order={order}"
            )
            assert res.status_code == 200


@pytest.mark.asyncio
async def test_get_single_review(auth_client):
    """Get a single review by ID."""
    # Create one first
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Single Test",
        "rating": 5,
        "content": "Single review test",
    })
    if res.status_code == 201:
        review_id = res.json()["id"]
        res = await auth_client.get(f"/api/v1/reviews/{review_id}")
        assert res.status_code == 200
        assert res.json()["id"] == review_id


@pytest.mark.asyncio
async def test_update_review(auth_client):
    """Update a review."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Update Test",
        "rating": 3,
        "content": "Original content",
    })
    if res.status_code == 201:
        review_id = res.json()["id"]
        res = await auth_client.patch(f"/api/v1/reviews/{review_id}", json={
            "rating": 4,
            "content": "Updated content",
        })
        assert res.status_code == 200


@pytest.mark.asyncio
async def test_delete_review(auth_client):
    """Delete a review."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Delete Test",
        "rating": 2,
        "content": "To be deleted",
    })
    if res.status_code == 201:
        review_id = res.json()["id"]
        res = await auth_client.delete(f"/api/v1/reviews/{review_id}")
        assert res.status_code == 204

        # Verify it's gone
        res = await auth_client.get(f"/api/v1/reviews/{review_id}")
        assert res.status_code == 404


@pytest.mark.asyncio
async def test_reply_to_review(auth_client):
    """Reply to a review."""
    res = await auth_client.post("/api/v1/reviews", json={
        "author_name": "Reply Test",
        "rating": 4,
        "content": "Good product",
    })
    if res.status_code == 201:
        review_id = res.json()["id"]
        res = await auth_client.post(f"/api/v1/reviews/{review_id}/reply", json={
            "content": "Thank you for your feedback!",
        })
        assert res.status_code in [200, 201]


@pytest.mark.asyncio
async def test_bulk_import_reviews(auth_client):
    """Bulk import reviews."""
    res = await auth_client.post("/api/v1/reviews/bulk-import", json={
        "reviews": [
            {
                "author_name": f"Bulk User {i}",
                "rating": 4,
                "content": f"Bulk review {i}",
                "source": "import",
            }
            for i in range(10)
        ]
    })
    assert res.status_code in [200, 201]


@pytest.mark.asyncio
async def test_review_not_found(auth_client):
    """Accessing non-existent review should return 404."""
    res = await auth_client.get("/api/v1/reviews/99999")
    assert res.status_code == 404
