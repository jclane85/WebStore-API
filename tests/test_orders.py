"""Tests for the orders endpoints."""

import pytest


@pytest.mark.asyncio
async def test_list_orders_returns_list(client):
    response = await client.get("/api/orders/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


@pytest.mark.asyncio
async def test_list_orders_contains_expected_fields(client):
    response = await client.get("/api/orders/")
    data = response.json()
    order = data[0]
    assert "id" in order
    assert "user_id" in order
    assert "status" in order
    assert "total" in order
    assert "created_at" in order
    assert "items" in order


@pytest.mark.asyncio
async def test_list_orders_includes_items(client):
    """Each order should include a list of order items."""
    response = await client.get("/api/orders/")
    data = response.json()
    # At least one order should have items based on seed data
    orders_with_items = [o for o in data if len(o["items"]) > 0]
    assert len(orders_with_items) > 0


@pytest.mark.asyncio
async def test_order_items_contain_expected_fields(client):
    response = await client.get("/api/orders/")
    data = response.json()
    orders_with_items = [o for o in data if len(o["items"]) > 0]
    item = orders_with_items[0]["items"][0]
    assert "id" in item
    assert "product_id" in item
    assert "quantity" in item
    assert "unit_price" in item


@pytest.mark.asyncio
async def test_list_orders_ordered_by_id(client):
    response = await client.get("/api/orders/")
    data = response.json()
    ids = [o["id"] for o in data]
    assert ids == sorted(ids)


@pytest.mark.asyncio
async def test_get_order_by_id(client):
    response = await client.get("/api/orders/1")
    assert response.status_code == 200
    order = response.json()
    assert order["id"] == 1
    assert order["user_id"] == 1
    assert order["status"] == "completed"
    assert order["total"] == 124.98
    assert isinstance(order["items"], list)


@pytest.mark.asyncio
async def test_get_order_includes_items(client):
    response = await client.get("/api/orders/1")
    order = response.json()
    assert len(order["items"]) > 0


@pytest.mark.asyncio
async def test_get_order_not_found(client):
    response = await client.get("/api/orders/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found"
