from fastapi import APIRouter, HTTPException, Query

from app.auth.dependencies import CurrentUser
from app.models.schemas import ProductOut
from app.db.connection import get_db

router = APIRouter()


@router.get("/", response_model=list[ProductOut])
async def list_products(
    user: CurrentUser,
    category_id: int | None = Query(None),
    active_only: bool = Query(True),
):
    db = await get_db()
    try:
        query = "SELECT id, name, description, price, category_id, stock_count, is_active FROM products WHERE 1=1"
        params: list = []

        if category_id is not None:
            query += " AND category_id = ?"
            params.append(category_id)

        if active_only:
            query += " AND is_active = ?"
            params.append(1)

        query += " ORDER BY id"
        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, user: CurrentUser):
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, name, description, price, category_id, stock_count, is_active FROM products WHERE id = ?",
            (product_id,),
        )
        row = await cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return dict(row)
    finally:
        await db.close()
