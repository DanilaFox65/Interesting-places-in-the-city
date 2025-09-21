from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database.models import Role
from src.dependencies.authentication import get_db
from src.role.schemas import RoleCreate, RoleOut, RoleUpdate
from datetime import datetime

router = APIRouter()

# Создание новой роли
@router.post(
    "/role/create",
    response_model=RoleOut,
    description="Создание новой роли",
    summary="Создание новой роли",
    responses={
        200: {"description": "Роль успешно создана"},
        400: {"description": "Ошибка валидации данных"},
    }
)
async def create_role(
    role: RoleCreate,
    db_connect: AsyncSession = Depends(get_db)
) -> RoleOut:
    # Проверка на существование роли с таким названием (если нужно, можно добавить такую проверку)
    existing_role = (await db_connect.execute(
        select(Role).filter(Role.name == role.name)
    )).scalar_one_or_none()

    if existing_role:
        raise HTTPException(status_code=400, detail="Роль с таким названием уже существует")

    # Создание новой роли
    new_role = Role(
        name=role.name
    )

    # Добавление в базу данных
    db_connect.add(new_role)
    await db_connect.commit()
    await db_connect.refresh(new_role)

    return RoleOut(
        id=new_role.id,
        name=new_role.name,
        created_at=new_role.created_at,
        updated_at=new_role.updated_at,
        deleted_at=new_role.deleted_at
    )


# Обновление роли
@router.put(
    "/role/{role_id}",
    response_model=RoleOut,
    description="Обновление данных роли",
    summary="Обновление данных роли",
    responses={
        200: {"description": "Роль успешно обновлена"},
        404: {"description": "Роль не найдена"},
    }
)
async def update_role(
    role_id: int,
    role_update: RoleUpdate,
    db_connect: AsyncSession = Depends(get_db)
) -> RoleOut:
    # Ищем роль по ID
    existing_role = (await db_connect.execute(
        select(Role).filter(Role.id == role_id)
    )).scalar_one_or_none()

    if not existing_role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    # Обновляем поля, переданные в запросе
    if role_update.name is not None:
        existing_role.name = role_update.name

    # Сохраняем изменения в базе данных
    db_connect.add(existing_role)
    await db_connect.commit()
    await db_connect.refresh(existing_role)

    return RoleOut(
        id=existing_role.id,
        name=existing_role.name,
        created_at=existing_role.created_at,
        updated_at=existing_role.updated_at,
        deleted_at=existing_role.deleted_at
    )


# Мягкое удаление роли
@router.delete(
    "/role/{role_id}",
    description="Мягкое удаление роли по id",
    summary="Мягкое удаление роли по id",
    responses={
        200: {"description": "Роль успешно удалена"},
        404: {"description": "Роль не найдена"},
        400: {"description": "Роль уже удалена"},
    }
)
async def soft_delete_role(
    role_id: int,
    db_connect: AsyncSession = Depends(get_db)
):
    # Ищем роль по ID
    existing_role = (await db_connect.execute(
        select(Role).filter(Role.id == role_id)
    )).scalar_one_or_none()

    if not existing_role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    # Проверка на уже удалённую роль
    if existing_role.deleted_at is not None:
        raise HTTPException(status_code=400, detail="Роль уже удалена")

    # Мягкое удаление (обновляем поле deleted_at)
    existing_role.deleted_at = datetime.utcnow()

    # Сохраняем изменения в базе данных
    db_connect.add(existing_role)
    await db_connect.commit()
    await db_connect.refresh(existing_role)

    return {"message": "Роль успешно удалена"}


# Полное удаление роли
@router.delete(
    "/role/full_delete/{role_id}",
    description="Полное удаление роли по id",
    summary="Полное удаление роли по id",
    responses={
        200: {"description": "Роль полностью удалена"},
        404: {"description": "Роль не найдена"},
    }
)
async def full_delete_role(
    role_id: int,
    db_connect: AsyncSession = Depends(get_db)
):
    # Ищем роль по ID
    existing_role = (await db_connect.execute(
        select(Role).filter(Role.id == role_id)
    )).scalar_one_or_none()

    if not existing_role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    # Полное удаление из базы данных
    await db_connect.delete(existing_role)
    await db_connect.commit()

    return {"message": "Роль полностью удалена"}


# Получение информации о роли
@router.get(
    "/role/{role_id}",
    response_model=RoleOut,
    description="Получение информации о роли",
    summary="Получение информации о роли",
    responses={
        200: {"description": "Информация о роли"},
        404: {"description": "Роль не найдена"},
    }
)
async def get_role_info(
    role_id: int,
    db_connect: AsyncSession = Depends(get_db)
) -> RoleOut:
    # Ищем роль по ID
    existing_role = (await db_connect.execute(
        select(Role).filter(Role.id == role_id)
    )).scalar_one_or_none()

    if not existing_role:
        raise HTTPException(status_code=404, detail="Роль не найдена")

    return RoleOut(
        id=existing_role.id,
        name=existing_role.name,
        created_at=existing_role.created_at,
        updated_at=existing_role.updated_at,
        deleted_at=existing_role.deleted_at
    )
