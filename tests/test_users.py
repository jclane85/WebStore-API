"""Tests for the users endpoints."""

import pytest


@pytest.mark.asyncio
async def test_list_users_returns_list(client):
    response = await client.get("/api/users/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


@pytest.mark.asyncio
async def test_list_users_contains_expected_fields(client):
    response = await client.get("/api/users/")
    data = response.json()
    user = data[0]
    assert "id" in user
    assert "email" in user
    assert "full_name" in user
    assert "role" in user
    assert "created_at" in user


@pytest.mark.asyncio
async def test_list_users_returns_seeded_data(client):
    response = await client.get("/api/users/")
    data = response.json()
    emails = [u["email"] for u in data]
    assert "alice@example.com" in emails
    assert "bob@example.com" in emails


@pytest.mark.asyncio
async def test_get_user_by_id(client):
    response = await client.get("/api/users/1")
    assert response.status_code == 200
    user = response.json()
    assert user["id"] == 1
    assert user["email"] == "alice@example.com"
    assert user["full_name"] == "Alice Johnson"
    assert user["role"] == "admin"


@pytest.mark.asyncio
async def test_get_user_not_found(client):
    response = await client.get("/api/users/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_list_users_ordered_by_id(client):
    response = await client.get("/api/users/")
    data = response.json()
    ids = [u["id"] for u in data]
    assert ids == sorted(ids)
