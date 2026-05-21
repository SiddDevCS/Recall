from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.api import UserCreate, UserOut
from app.services.auth import create_access_token, get_or_create_user, get_user_by_id
from uuid import UUID

router = APIRouter()


@router.post("/login", response_model=dict)
async def login(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """Simple email login for MVP — creates user if needed."""
    user = await get_or_create_user(db, payload.email, payload.name)
    token = create_access_token(user.id, user.email)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": UserOut.model_validate(user),
    }


@router.get("/me", response_model=UserOut)
async def me(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    user = await get_user_by_id(db, user_id)
    if not user:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="User not found")
    return UserOut.model_validate(user)
