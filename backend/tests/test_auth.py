"""Tests for authentication endpoints."""
import pytest


@pytest.mark.asyncio
async def test_register(client):
    res = await client.post("/api/v1/auth/register", json={
        "name": "Test User",
        "email": "newuser@example.com",
        "password": "testpassword123",
        "organization_name": "Test Org",
    })
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user"]["email"] == "newuser@example.com"


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    await client.post("/api/v1/auth/register", json={
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "testpassword123",
    })
    res = await client.post("/api/v1/auth/register", json={
        "name": "Test User 2",
        "email": "duplicate@example.com",
        "password": "testpassword123",
    })
    assert res.status_code == 409


@pytest.mark.asyncio
async def test_login(client):
    # Register first
    await client.post("/api/v1/auth/register", json={
        "name": "Login Test",
        "email": "logintest@example.com",
        "password": "testpassword123",
    })
    res = await client.post("/api/v1/auth/login", json={
        "email": "logintest@example.com",
        "password": "testpassword123",
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={
        "name": "Wrong Pass",
        "email": "wrongpass@example.com",
        "password": "testpassword123",
    })
    res = await client.post("/api/v1/auth/login", json={
        "email": "wrongpass@example.com",
        "password": "wrongpassword",
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_get_me(auth_client):
    res = await auth_client.get("/api/v1/auth/me")
    assert res.status_code == 200
    data = res.json()
    assert data["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_change_password(auth_client):
    res = await auth_client.post("/api/v1/auth/change-password", json={
        "current_password": "testpassword123",
        "new_password": "newpassword456",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_forgot_password(client):
    res = await client.post("/api/v1/auth/forgot-password", json={
        "email": "test@example.com",
    })
    assert res.status_code == 200


@pytest.mark.asyncio
async def test_unauthorized_access(client):
    res = await client.get("/api/v1/auth/me")
    assert res.status_code == 401
