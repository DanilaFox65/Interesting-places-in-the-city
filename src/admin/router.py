import hashlib
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.session import get_db
from database.models import User
from src.admin.schemas import adminUserUpdate, adminInfo

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/hard_delete_user", description="Полное удаление пользователя из базы данных")
async def hard_delete_user(
        id: int,
        db_connect: AsyncSession = Depends(get_db),
):
    user_data: User = (await db_connect.execute(
        select(User).filter(User.id == id)
    )).scalar_one_or_none()

    if not user_data:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не найден")

    await db_connect.delete(user_data)
    await db_connect.commit()

    return {"message": "Пользователь успешно удалён из базы данных!"}


@router.post("/change_data", description="Изменение данных пользователя")
async def change_data(
        id: int,
        user_update: adminUserUpdate,
        db_connect: AsyncSession = Depends(get_db),
):
    user_data: User = (await db_connect.execute(select(User).filter(User.id == id))).scalar_one_or_none()

    if not user_data:
        raise HTTPException(status_code=404, detail="Пользователь не найден!")

    if user_update.email:
        user_data.email = user_update.email

    if user_update.password:
        user_data.password_hash = hashlib.sha256(user_update.password.encode()).hexdigest()

    if user_update.name:
        user_data.name = user_update.name

    if user_update.role_id is not None:
        user_data.role_id = user_update.role_id

    user_data.updated_at = datetime.now()

    await db_connect.commit()
    await db_connect.refresh(user_data)

    return {"message": "Данные пользователя успешно изменены!"}


@router.post("/delete_user", description="Мягкое удаление пользователя")
async def delete_user(
        id: int,
        db_connect: AsyncSession = Depends(get_db),
):
    user_data: User = (await db_connect.execute(
        select(User).filter(User.id == id, User.deleted_at.is_(None))
    )).scalar_one_or_none()

    if not user_data:
        raise HTTPException(status_code=404, detail="Пользователь с таким id не найден или уже удалён")

    user_data.deleted_at = datetime.now()
    await db_connect.commit()

    return {"message": "Пользователь успешно удалён!"}


@router.post("/look_info", response_model=adminInfo, description="Просмотр информации о пользователе")
async def look_info(
        email: str,
        db_connect: AsyncSession = Depends(get_db)
):
    user_info: User = (await db_connect.execute(select(User).filter(User.email == email))).scalar_one_or_none()

    if not user_info:
        raise HTTPException(status_code=404, detail="Пользователь в системе не найден")

    return adminInfo(
        email=user_info.email,
        name=user_info.name,
        role_id=user_info.role_id
    )
