"""Tests for the products endpoints."""

import pytest


@pytest.mark.asyncio
async def test_list_products_returns_list(client):
    response = await client.get("/api/products/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


@pytest.mark.asyncio
async def test_list_products_contains_expected_fields(client):
    response = await client.get("/api/products/")
    data = response.json()
    product = data[0]
    assert "id" in product
    assert "name" in product
    assert "price" in product
    assert "category_id" in product
    assert "stock_count" in product
    assert "is_active" in product


@pytest.mark.asyncio
async def test_list_products_default_active_only(client):
    """By default, only active products should be returned."""
    response = await client.get("/api/products/")
    data = response.json()
    assert all(p["is_active"] for p in data)


@pytest.mark.asyncio
async def test_list_products_active_only_false(client):
    """When active_only=false, all products should be returned."""
    response = await client.get("/api/products/", params={"active_only": "false"})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_list_products_filter_by_category(client):
    """Filter products by category_id."""
    response = await client.get("/api/products/", params={"category_id": 1})
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert all(p["category_id"] == 1 for p in data)


@pytest.mark.asyncio
async def test_list_products_filter_by_nonexistent_category(client):
    """Filtering by a category with no products returns empty list."""
    response = await client.get("/api/products/", params={"category_id": 9999})
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_products_ordered_by_id(client):
    response = await client.get("/api/products/")
    data = response.json()
    ids = [p["id"] for p in data]
    assert ids == sorted(ids)


@pytest.mark.asyncio
async def test_get_product_by_id(client):
    response = await client.get("/api/products/1")
    assert response.status_code == 200
    product = response.json()
    assert product["id"] == 1
    assert product["name"] == "Wireless Headphones"
    assert product["price"] == 89.99


@pytest.mark.asyncio
async def test_get_product_not_found(client):
    response = await client.get("/api/products/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


@pytest.mark.asyncio
async def test_list_products_category_and_active_combined(client):
    """Combining category_id and active_only filters."""
    response = await client.get("/api/products/", params={"category_id": 2, "active_only": "true"})
    assert response.status_code == 200
    data = response.json()
    assert all(p["category_id"] == 2 and p["is_active"] for p in data)
