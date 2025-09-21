from pydantic import BaseModel, validator, Field
from typing import Optional
from datetime import datetime

# Схема для создания отзыва
class ReviewCreate(BaseModel):
    user_id: int  # Идентификатор пользователя (обязательное поле)
    place_id: int  # Идентификатор места (обязательное поле)
    rating: int = Field(..., ge=1, le=5)  # Рейтинг от 1 до 5 (обязательное поле)
    comment: Optional[str] = None  # Комментарий (необязательное поле)

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy

# Схема для вывода отзыва
class ReviewOut(BaseModel):
    id: int  # Идентификатор отзыва (обязательное поле)
    user_id: int  # Идентификатор пользователя (обязательное поле)
    place_id: int  # Идентификатор места (обязательное поле)
    rating: int  # Рейтинг от 1 до 5 (обязательное поле)
    comment: Optional[str] = None  # Комментарий (необязательное поле)
    created_at: datetime  # Дата создания отзыва
    updated_at: datetime  # Дата последнего обновления отзыва
    deleted_at: Optional[datetime] = None  # Дата удаления отзыва (если применимо)

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy

# Схема для обновления отзыва
class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)  # Рейтинг от 1 до 5 (необязательное поле)
    comment: Optional[str] = None  # Комментарий (необязательное поле)

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy