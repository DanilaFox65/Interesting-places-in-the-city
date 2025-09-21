from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database.models import Review, Place, User
from src.dependencies.authentication import get_db, get_current_user
from src.review.schemas import ReviewCreate, ReviewOut, ReviewUpdate
from datetime import datetime

router = APIRouter()

# Получение всех отзывов для места
@router.get(
    "/places/{place_id}/reviews",
    response_model=list[ReviewOut],
    description="Получение всех отзывов для места",
    summary="Получение всех отзывов для места",
    responses={
        200: {"description": "Список отзывов для места"},
        404: {"description": "Место не найдено"},
    }
)
async def get_reviews_for_place(
    place_id: int,
    db_connect: AsyncSession = Depends(get_db)
) -> list[ReviewOut]:
    # Проверка существования места
    place = (await db_connect.execute(
        select(Place).filter(Place.id == place_id)
    )).scalar_one_or_none()

    if not place:
        raise HTTPException(status_code=404, detail="Место не найдено")

    # Получение всех отзывов для места
    reviews = (await db_connect.execute(
        select(Review).filter(Review.place_id == place_id, Review.deleted_at.is_(None))
    )).scalars().all()

    return [
        ReviewOut(
            id=review.id,
            user_id=review.user_id,
            place_id=review.place_id,
            rating=review.rating,
            comment=review.comment,
            created_at=review.created_at,
            updated_at=review.updated_at,
            deleted_at=review.deleted_at
        )
        for review in reviews
    ]


# Добавление отзыва к месту
@router.post(
    "/places/{place_id}/reviews",
    response_model=ReviewOut,
    description="Добавление отзыва к месту",
    summary="Добавление отзыва к месту",
    responses={
        200: {"description": "Отзыв успешно добавлен"},
        404: {"description": "Место не найдено"},
        400: {"description": "Ошибка валидации данных"},
    }
)
async def add_review_to_place(
    place_id: int,
    review: ReviewCreate,
    db_connect: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ReviewOut:
    # Проверка существования места
    place = (await db_connect.execute(
        select(Place).filter(Place.id == place_id)
    )).scalar_one_or_none()

    if not place:
        raise HTTPException(status_code=404, detail="Место не найдено")

    # Создание нового отзыва
    new_review = Review(
        user_id=current_user.id,
        place_id=place_id,
        rating=review.rating,
        comment=review.comment
    )

    # Добавление в базу данных
    db_connect.add(new_review)
    await db_connect.commit()
    await db_connect.refresh(new_review)

    return ReviewOut(
        id=new_review.id,
        user_id=new_review.user_id,
        place_id=new_review.place_id,
        rating=new_review.rating,
        comment=new_review.comment,
        created_at=new_review.created_at,
        updated_at=new_review.updated_at,
        deleted_at=new_review.deleted_at
    )


# Удаление отзыва
@router.delete(
    "/reviews/{review_id}",
    description="Удаление отзыва",
    summary="Удаление отзыва",
    responses={
        200: {"description": "Отзыв успешно удалён"},
        404: {"description": "Отзыв не найден"},
        403: {"description": "Нет прав на удаление отзыва"},
    }
)
async def delete_review(
    review_id: int,
    db_connect: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Ищем отзыв по ID
    review = (await db_connect.execute(
        select(Review).filter(Review.id == review_id)
    )).scalar_one_or_none()

    if not review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")

    # Проверка прав на удаление (только автор отзыва может его удалить)
    if review.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет прав на удаление отзыва")

    # Мягкое удаление (обновляем поле deleted_at)
    review.deleted_at = datetime.utcnow()

    # Сохраняем изменения в базе данных
    db_connect.add(review)
    await db_connect.commit()
    await db_connect.refresh(review)

    return {"message": "Отзыв успешно удалён"}