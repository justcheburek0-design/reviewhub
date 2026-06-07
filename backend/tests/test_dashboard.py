"""Tests for dashboard and analytics endpoints."""
import pytest


@pytest.mark.asyncio
async def test_dashboard_stats(auth_client):
    res = await auth_client.get("/api/v1/dashboard/stats")
    assert res.status_code == 200
    data = res.json()
    assert "total_reviews" in data


@pytest.mark.asyncio
async def test_dashboard_trends(auth_client):
    res = await auth_client.get("/api/v1/dashboard/trends")
    assert res.status_code == 200
    data = res.json()
    assert "data" in data or isinstance(data, list)


@pytest.mark.asyncio
async def test_sentiment_breakdown(auth_client):
    res = await auth_client.get("/api/v1/dashboard/sentiment-breakdown")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_source_breakdown(auth_client):
    res = await auth_client.get("/api/v1/dashboard/source-breakdown")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_analytics_detailed(auth_client):
    res = await auth_client.get("/api/v1/analytics/detailed")
    assert res.status_code in [200, 403]  # 403 if not premium


@pytest.mark.asyncio
async def test_analytics_export(auth_client):
    res = await auth_client.get("/api/v1/analytics/export?format=csv")
    assert res.status_code in [200, 403]


@pytest.mark.asyncio
async def test_widget_crud(auth_client):
    # Create
    res = await auth_client.post("/api/v1/widgets", json={
        "name": "Test Widget",
        "type": "inline",
        "max_reviews": 10,
    })
    assert res.status_code == 201
    widget_id = res.json()["id"]

    # List
    res = await auth_client.get("/api/v1/widgets")
    assert res.status_code == 200

    # Get
    res = await auth_client.get(f"/api/v1/widgets/{widget_id}")
    assert res.status_code == 200

    # Update
    res = await auth_client.patch(f"/api/v1/widgets/{widget_id}", json={"max_reviews": 20})
    assert res.status_code == 200

    # Embed code
    res = await auth_client.get(f"/api/v1/widgets/{widget_id}/embed-code")
    assert res.status_code == 200
    assert "code" in res.json()

    # Delete
    res = await auth_client.delete(f"/api/v1/widgets/{widget_id}")
    assert res.status_code == 204


@pytest.mark.asyncio
async def test_billing_plans(auth_client):
    res = await auth_client.get("/api/v1/billing/plans")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) > 0


@pytest.mark.asyncio
async def test_invoices(auth_client):
    res = await auth_client.get("/api/v1/billing/invoices")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_settings_organization(auth_client):
    res = await auth_client.get("/api/v1/settings/organization")
    assert res.status_code == 200

    res = await auth_client.patch("/api/v1/settings/organization", json={
        "name": "Updated Org Name",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_settings_members(auth_client):
    res = await auth_client.get("/api/v1/settings/members")
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_webhook_review_endpoint(client):
    res = await client.post("/api/v1/webhooks/review", json={
        "external_id": "ext-123",
        "author_name": "Webhook User",
        "rating": 5,
        "content": "Integrated review",
    })
    assert res.status_code in [200, 201, 400, 422]
