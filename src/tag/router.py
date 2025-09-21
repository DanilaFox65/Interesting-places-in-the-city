from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime

from database.models import Tag  # Импорт модели Tag
from src.dependencies.authentication import get_db  # Функция для получения асинхронной сессии
from src.tag.schemas import TagCreate, TagOut, TagUpdate  # Импорт схем

router = APIRouter()

# Создание нового тега
@router.post(
    "/tags/create",  # Уникальный путь для тегов
    response_model=TagOut,
    description="Создание нового тега",
    summary="Создание нового тега",
    responses={
        200: {"description": "Тег успешно создан"},
        400: {"description": "Ошибка валидации данных"},
    }
)
async def create_tag(
    tag: TagCreate,
    db_connect: AsyncSession = Depends(get_db)
) -> TagOut:
    # Проверка на существование тега с таким названием
    existing_tag = (await db_connect.execute(
        select(Tag).filter(Tag.name == tag.name)
    )).scalar_one_or_none()

    if existing_tag:
        raise HTTPException(status_code=400, detail="Тег с таким названием уже существует")

    # Создание нового тега
    new_tag = Tag(
        name=tag.name
    )

    # Добавление в базу данных
    db_connect.add(new_tag)
    await db_connect.commit()
    await db_connect.refresh(new_tag)

    return TagOut(
        id=new_tag.id,
        name=new_tag.name,
        created_at=new_tag.created_at,
        updated_at=new_tag.updated_at,
        deleted_at=new_tag.deleted_at
    )


# Мягкое удаление тега
@router.delete(
    "/{tag_id}",
    description="Мягкое удаление тега по id",
    summary="Мягкое удаление тега по id",
    responses={
        200: {"description": "Тег успешно удален"},
        404: {"description": "Тег не найден"},
        400: {"description": "Тег уже удален"},
    }
)
async def soft_delete_tag(
    tag_id: int,
    db_connect: AsyncSession = Depends(get_db)
):
    # Ищем тег по ID
    existing_tag = (await db_connect.execute(
        select(Tag).filter(Tag.id == tag_id)
    )).scalar_one_or_none()

    if not existing_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")

    # Проверка на уже удалённый тег
    if existing_tag.deleted_at is not None:
        raise HTTPException(status_code=400, detail="Тег уже удален")

    # Мягкое удаление (обновляем поле deleted_at)
    existing_tag.deleted_at = datetime.utcnow()

    # Сохраняем изменения в базе данных
    db_connect.add(existing_tag)
    await db_connect.commit()
    await db_connect.refresh(existing_tag)

    return {"message": "Тег успешно удален"}


# Полное удаление тега
@router.delete(
    "/full_delete/{tag_id}",
    description="Полное удаление тега по id",
    summary="Полное удаление тега по id",
    responses={
        200: {"description": "Тег полностью удален"},
        404: {"description": "Тег не найден"},
    }
)
async def full_delete_tag(
    tag_id: int,
    db_connect: AsyncSession = Depends(get_db)
):
    # Ищем тег по ID
    existing_tag = (await db_connect.execute(
        select(Tag).filter(Tag.id == tag_id)
    )).scalar_one_or_none()

    if not existing_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")

    # Полное удаление из базы данных
    await db_connect.delete(existing_tag)
    await db_connect.commit()

    return {"message": "Тег полностью удален"}


# Получение информации о теге
@router.get(
    "/{tag_id}",
    response_model=TagOut,
    description="Получение информации о теге",
    summary="Получение информации о теге",
    responses={
        200: {"description": "Информация о теге"},
        404: {"description": "Тег не найден"},
    }
)
async def get_tag_info(
    tag_id: int,
    db_connect: AsyncSession = Depends(get_db)
) -> TagOut:
    # Ищем тег по ID
    existing_tag = (await db_connect.execute(
        select(Tag).filter(Tag.id == tag_id)
    )).scalar_one_or_none()

    if not existing_tag:
        raise HTTPException(status_code=404, detail="Тег не найден")

    return TagOut(
        id=existing_tag.id,
        name=existing_tag.name,
        created_at=existing_tag.created_at,
        updated_at=existing_tag.updated_at,
        deleted_at=existing_tag.deleted_at
    )