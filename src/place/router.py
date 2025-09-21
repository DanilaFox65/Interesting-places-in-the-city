from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from datetime import datetime

from database.models import Place, Tag
from src.dependencies.authentication import get_db
from src.place.schemas import PlaceCreate, PlaceOut, PlaceUpdate

router = APIRouter(prefix="/place", tags=["place"])


# Получить детали места по ID
@router.get("/{place_id}", response_model=PlaceOut)
async def get_place(
    place_id: int,
    db_connect: AsyncSession = Depends(get_db)
) -> PlaceOut:
    place = (await db_connect.execute(
        select(Place).filter(Place.id == place_id)
    )).scalar_one_or_none()

    if not place or place.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Место не найдено"
        )

    return PlaceOut(
        id=place.id,
        name=place.name,
        address=place.address,
        longitude=place.longitude,
        latitude=place.latitude,
        description=place.description,
        route=place.route,
        type=place.type,
        event_date=place.event_date,
        created_at=place.created_at,
        updated_at=place.updated_at,
        deleted_at=place.deleted_at,
        tags=[tag.id for tag in place.tags],
        images=place.images  # Включаем изображения в ответ
    )


# Получить список мест
@router.get("/", response_model=List[PlaceOut])
async def get_places(
    skip: int = Query(0, description="Количество пропущенных мест"),
    limit: int = Query(16, description="Количество возвращаемых мест"),
    db_connect: AsyncSession = Depends(get_db)
) -> List[PlaceOut]:
    result = await db_connect.execute(
        select(Place)
        .filter(Place.deleted_at.is_(None))
        .order_by(Place.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    places = result.scalars().all()

    return [
        PlaceOut(
            id=place.id,
            name=place.name,
            address=place.address,
            longitude=place.longitude,
            latitude=place.latitude,
            description=place.description,
            route=place.route,
            type=place.type,
            event_date=place.event_date,
            created_at=place.created_at,
            updated_at=place.updated_at,
            deleted_at=place.deleted_at,
            tags=[tag.id for tag in place.tags],
            images=place.images  # Включаем изображения в ответ
        )
        for place in places
    ]


# Создать новое место
@router.post("/", response_model=PlaceOut, status_code=status.HTTP_201_CREATED)
async def create_place(
    place: PlaceCreate,
    db_connect: AsyncSession = Depends(get_db)
) -> PlaceOut:
    new_place = Place(
        name=place.name,
        address=place.address,
        longitude=place.longitude,
        latitude=place.latitude,
        description=place.description,
        route=place.route,
        type=place.type,
        event_date=place.event_date,
        images=place.images,  # Сохраняем ссылки на изображения
    )

    if place.tags:
        tags = (await db_connect.execute(
            select(Tag).filter(Tag.id.in_(place.tags))
        )).scalars().all()
        if not tags:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Теги не найдены"
            )
        new_place.tags = tags

    db_connect.add(new_place)
    await db_connect.commit()
    await db_connect.refresh(new_place)

    return PlaceOut(
        id=new_place.id,
        name=new_place.name,
        address=new_place.address,
        longitude=new_place.longitude,
        latitude=new_place.latitude,
        description=new_place.description,
        route=new_place.route,
        type=new_place.type,
        event_date=new_place.event_date,
        created_at=new_place.created_at,
        updated_at=new_place.updated_at,
        deleted_at=new_place.deleted_at,
        tags=[tag.id for tag in new_place.tags],
        images=new_place.images  # Включаем изображения в ответ
    )


# Обновить место по ID
@router.put("/{place_id}", response_model=PlaceOut)
async def update_place(
    place_id: int,
    place_data: PlaceUpdate,
    db_connect: AsyncSession = Depends(get_db)
) -> PlaceOut:
    place = (await db_connect.execute(
        select(Place).filter(Place.id == place_id)
    )).scalar_one_or_none()

    if not place or place.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Место не найдено"
        )

    for key, value in place_data.dict(exclude_unset=True).items():
        if key == "tags" and value is not None:
            tags = (await db_connect.execute(
                select(Tag).filter(Tag.id.in_(value))
            )).scalars().all()
            if not tags:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Теги не найдены"
                )
            setattr(place, key, tags)
        elif key == "images" and value is not None:
            setattr(place, key, value)  # Обновляем изображения
        else:
            setattr(place, key, value)

    place.updated_at = datetime.utcnow()
    db_connect.add(place)
    await db_connect.commit()
    await db_connect.refresh(place)

    return PlaceOut(
        id=place.id,
        name=place.name,
        address=place.address,
        longitude=place.longitude,
        latitude=place.latitude,
        description=place.description,
        route=place.route,
        type=place.type,
        event_date=place.event_date,
        created_at=place.created_at,
        updated_at=place.updated_at,
        deleted_at=place.deleted_at,
        tags=[tag.id for tag in place.tags],
        images=place.images  # Включаем изображения в ответ
    )


# Удалить место по ID
@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_place(
    place_id: int,
    db_connect: AsyncSession = Depends(get_db)
):
    place = (await db_connect.execute(
        select(Place).filter(Place.id == place_id)
    )).scalar_one_or_none()

    if not place or place.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Место не найдено"
        )

    place.deleted_at = datetime.utcnow()
    db_connect.add(place)
    await db_connect.commit()
