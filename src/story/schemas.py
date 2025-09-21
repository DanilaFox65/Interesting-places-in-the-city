from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# Схема для создания истории
class StoryBase(BaseModel):
    description: str
    images: Optional[List[str]] = []  # Список ссылок на изображения

class StoryCreate(StoryBase):
    pass

# Схема для вывода истории
class StoryOut(StoryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        orm_mode = True

# Схема для вывода истории с изображениями
class StoryWithImagesOut(StoryOut):
    images: List[str] = []  # Ссылки на изображения