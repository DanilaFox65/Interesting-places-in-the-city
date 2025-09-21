from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

# Схема для создания роли
class RoleCreate(BaseModel):
    name: str  # Название роли (обязательное поле, должно быть уникальным)

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy

# Схема для вывода роли
class RoleOut(BaseModel):
    id: int  # Идентификатор роли (обязательное поле)
    name: str  # Название роли (обязательное поле)
    created_at: datetime  # Дата создания роли
    updated_at: datetime  # Дата последнего обновления роли
    deleted_at: Optional[datetime] = None  # Дата удаления роли (если применимо)

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy

# Схема для обновления роли
class RoleUpdate(BaseModel):
    name: Optional[str] = None  # Название роли, которое можно обновить

    class Config:
        orm_mode = True  # Параметр для использования моделей SQLAlchemy
