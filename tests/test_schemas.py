"""Tests for Pydantic response schemas."""

import pytest
from datetime import datetime
from pydantic import ValidationError

from app.models.schemas import UserOut, ProductOut, OrderItemOut, OrderOut


class TestUserOut:
    def test_valid_user(self):
        user = UserOut(
            id=1,
            email="test@example.com",
            full_name="Test User",
            role="admin",
            created_at=datetime(2026, 1, 1),
        )
        assert user.id == 1
        assert user.email == "test@example.com"

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            UserOut(id=1, email="test@example.com", full_name="Test")  # missing role, created_at


class TestProductOut:
    def test_valid_product(self):
        product = ProductOut(
            id=1,
            name="Widget",
            description="A fine widget",
            price=19.99,
            category_id=1,
            stock_count=100,
            is_active=True,
        )
        assert product.name == "Widget"
        assert product.price == 19.99

    def test_nullable_fields(self):
        product = ProductOut(
            id=1,
            name="Widget",
            description=None,
            price=9.99,
            category_id=None,
            stock_count=0,
            is_active=False,
        )
        assert product.description is None
        assert product.category_id is None

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            ProductOut(id=1, name="Widget")  # missing price, stock_count, is_active


class TestOrderItemOut:
    def test_valid_order_item(self):
        item = OrderItemOut(id=1, product_id=5, quantity=2, unit_price=29.99)
        assert item.quantity == 2
        assert item.unit_price == 29.99

    def test_nullable_product_id(self):
        item = OrderItemOut(id=1, product_id=None, quantity=1, unit_price=10.00)
        assert item.product_id is None


class TestOrderOut:
    def test_valid_order_with_items(self):
        order = OrderOut(
            id=1,
            user_id=1,
            status="pending",
            total=59.98,
            created_at=datetime(2026, 1, 1),
            items=[
                OrderItemOut(id=1, product_id=1, quantity=2, unit_price=29.99),
            ],
        )
        assert order.total == 59.98
        assert len(order.items) == 1

    def test_order_default_empty_items(self):
        order = OrderOut(
            id=1,
            user_id=1,
            status="completed",
            total=0,
            created_at=datetime(2026, 1, 1),
        )
        assert order.items == []

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            OrderOut(id=1, user_id=1)  # missing status, total, created_at
