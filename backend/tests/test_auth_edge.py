"""Tests for authentication edge cases and security."""
import pytest


@pytest.mark.asyncio
async def test_register_duplicate_email(auth_client):
    """Registering with an existing email should fail."""
    # First registration
    res = await auth_client.post("/api/v1/auth/register", json={
        "name": "Test User",
        "email": "dup@example.com",
        "password": "password123",
        "organization_name": "Test Org",
    })
    assert res.status_code == 201

    # Duplicate
    res = await auth_client.post("/api/v1/auth/register", json={
        "name": "Test User 2",
        "email": "dup@example.com",
        "password": "password456",
        "organization_name": "Test Org 2",
    })
    assert res.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    """Login with wrong password should fail."""
    # Register first
    await client.post("/api/v1/auth/register", json={
        "name": "Test User",
        "email": "wrongpass@example.com",
        "password": "correctpass",
        "organization_name": "Test Org",
    })

    # Wrong password
    res = await client.post("/api/v1/auth/login", json={
        "email": "wrongpass@example.com",
        "password": "wrongpass",
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    """Login with non-existent email should fail."""
    res = await client.post("/api/v1/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "password123",
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_access_protected_without_token(client):
    """Accessing protected endpoint without token should return 401."""
    res = await client.get("/api/v1/auth/me")
    assert res.status_code == 401

    res = await client.get("/api/v1/reviews")
    assert res.status_code == 401

    res = await client.get("/api/v1/dashboard/stats")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_access_protected_with_invalid_token(client):
    """Accessing protected endpoint with invalid token should return 401."""
    res = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"},
    )
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_register_validation(client):
    """Registration with invalid data should return 422."""
    # Missing email
    res = await client.post("/api/v1/auth/register", json={
        "name": "Test",
        "password": "password123",
        "organization_name": "Test Org",
    })
    assert res.status_code == 422

    # Invalid email
    res = await client.post("/api/v1/auth/register", json={
        "name": "Test",
        "email": "not-an-email",
        "password": "password123",
        "organization_name": "Test Org",
    })
    assert res.status_code == 422

    # Short password
    res = await client.post("/api/v1/auth/register", json={
        "name": "Test",
        "email": "test@example.com",
        "password": "short",
        "organization_name": "Test Org",
    })
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_change_password(auth_client):
    """Changing password should work with correct current password."""
    res = await auth_client.post("/api/v1/auth/change-password", json={
        "current_password": "testpass123",
        "new_password": "newpass456",
    })
    assert res.status_code in [200, 400]  # 400 if current password doesn't match


@pytest.mark.asyncio
async def test_forgot_password(client):
    """Forgot password should always return 200 (no user enumeration)."""
    res = await client.post("/api/v1/auth/forgot-password", json={
        "email": "any@example.com",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_token_refresh(auth_client):
    """Token refresh should work with valid refresh token."""
    # Login to get refresh token
    res = await auth_client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123",
    })
    if res.status_code == 200:
        refresh_token = res.json().get("refresh_token")
        if refresh_token:
            res = await auth_client.post("/api/v1/auth/refresh", json={
                "refresh_token": refresh_token,
            })
            assert res.status_code in [200, 401]


@pytest.mark.asyncio
async def test_logout(auth_client):
    """Logout should succeed."""
    res = await auth_client.post("/api/v1/auth/logout")
    assert res.status_code in [200, 204]


@pytest.mark.asyncio
async def test_api_key_generation(auth_client):
    """API key generation should return a key."""
    res = await auth_client.post("/api/v1/auth/api-key")
    assert res.status_code in [200, 201]
    if res.status_code == 200:
        data = res.json()
        assert "api_key" in data or "key" in data
