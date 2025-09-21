from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# Схема для создания места
class PlaceCreate(BaseModel):
    name: str = Field(..., max_length=255, description="Название места")
    address: str = Field(..., max_length=255, description="Адрес места")
    longitude: float = Field(..., description="Долгота")
    latitude: float = Field(..., description="Широта")
    description: str = Field(..., description="Описание места")
    route: str = Field(..., description="Маршрут до места")
    type: str = Field(..., max_length=50, description="Тип места")
    event_date: Optional[datetime] = Field(None, description="Дата события (если применимо)")  # По умолчанию None
    tags: Optional[List[int]] = Field(None, description="Список ID тегов")
    images: Optional[List[str]] = Field(None, description="Список ссылок на изображения")  # Ссылки на изображения

# Схема для обновления места
class PlaceUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255, description="Название места")
    address: Optional[str] = Field(None, max_length=255, description="Адрес места")
    longitude: Optional[float] = Field(None, description="Долгота")
    latitude: Optional[float] = Field(None, description="Широта")
    description: Optional[str] = Field(None, description="Описание места")
    route: Optional[str] = Field(None, description="Маршрут до места")
    type: Optional[str] = Field(None, max_length=50, description="Тип места")
    event_date: Optional[datetime] = Field(None, description="Дата события (если применимо)")  # По умолчанию None
    tags: Optional[List[int]] = Field(None, description="Список ID тегов")
    images: Optional[List[str]] = Field(None, description="Список ссылок на изображения")

# Схема для вывода места
class PlaceOut(BaseModel):
    id: int = Field(..., description="ID места")
    name: str = Field(..., description="Название места")
    address: str = Field(..., description="Адрес места")
    longitude: float = Field(..., description="Долгота")
    latitude: float = Field(..., description="Широта")
    description: str = Field(..., description="Описание места")
    route: str = Field(..., description="Маршрут до места")
    type: str = Field(..., description="Тип места")
    event_date: Optional[datetime] = Field(None, description="Дата события (если применимо)")  # По умолчанию None
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    deleted_at: Optional[datetime] = Field(None, description="Дата удаления")
    tags: List[int] = Field(..., description="Список ID тегов")
    images: Optional[List[str]] = Field(None, description="Список ссылок на изображения")  # Ссылки на изображения

    class Config:
        from_attributes = True


# Схема для загрузки изображений
class ImageUploadResponse(BaseModel):
    url: str = Field(..., description="Ссылка на загруженное изображение")