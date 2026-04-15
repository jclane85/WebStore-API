from fastapi import APIRouter, HTTPException

from app.auth.dependencies import CurrentUser
from app.models.schemas import UserOut
from app.db.connection import get_db

router = APIRouter()


@router.get("/", response_model=list[UserOut])
async def list_users(user: CurrentUser):
    db = await get_db()
    try:
        cursor = await db.execute("SELECT id, email, full_name, role, created_at FROM users ORDER BY id")
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: int, user: CurrentUser):
    db = await get_db()
    try:
        cursor = await db.execute("SELECT id, email, full_name, role, created_at FROM users WHERE id = ?", (user_id,))
        row = await cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="User not found")
        return dict(row)
    finally:
        await db.close()
