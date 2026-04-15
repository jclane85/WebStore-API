from pydantic import BaseModel
from datetime import datetime


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    created_at: datetime


class ProductOut(BaseModel):
    id: int
    name: str
    description: str | None
    price: float
    category_id: int | None
    stock_count: int
    is_active: bool


class OrderItemOut(BaseModel):
    id: int
    product_id: int | None
    quantity: int
    unit_price: float


class OrderOut(BaseModel):
    id: int
    user_id: int
    status: str
    total: float
    created_at: datetime
    items: list[OrderItemOut] = []
