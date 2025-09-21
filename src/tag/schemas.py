from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Схема для создания тега
class TagCreate(BaseModel):
    name: str  # Название тега (обязательное поле, должно быть уникальным)

    class Config:
        orm_mode = True

# Схема для обновления тега
class TagUpdate(BaseModel):
    name: Optional[str] = None  # Название тега (необязательное для обновления)

    class Config:
        orm_mode = True

# Схема для вывода тега
class TagOut(BaseModel):
    id: int  # Идентификатор тега (обязательное поле, PK, автоинкремент)
    name: str  # Название тега (обязательное поле, должно быть уникальным, не null)
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        orm_mode = True
