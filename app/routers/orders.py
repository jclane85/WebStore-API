from fastapi import APIRouter, HTTPException

from app.auth.dependencies import CurrentUser
from app.models.schemas import OrderOut, OrderItemOut
from app.db.connection import get_db

router = APIRouter()


@router.get("/", response_model=list[OrderOut])
async def list_orders(user: CurrentUser):
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, user_id, status, total, created_at FROM orders ORDER BY id"
        )
        order_rows = await cursor.fetchall()
        orders = []
        for o in order_rows:
            o_dict = dict(o)
            item_cursor = await db.execute(
                "SELECT id, product_id, quantity, unit_price FROM order_items WHERE order_id = ?", (o_dict["id"],)
            )
            items = await item_cursor.fetchall()
            o_dict["items"] = [dict(i) for i in items]
            orders.append(o_dict)
        return orders
    finally:
        await db.close()


@router.get("/{order_id}", response_model=OrderOut)
async def get_order(order_id: int, user: CurrentUser):
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, user_id, status, total, created_at FROM orders WHERE id = ?", (order_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Order not found")
        item_cursor = await db.execute(
            "SELECT id, product_id, quantity, unit_price FROM order_items WHERE order_id = ?", (order_id,)
        )
        items = await item_cursor.fetchall()
        order = dict(row)
        order["items"] = [dict(i) for i in items]
        return order
    finally:
        await db.close()
