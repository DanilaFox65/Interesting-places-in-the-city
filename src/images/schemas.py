from pydantic import BaseModel
from typing import List

class StoryOutWithImageUrls(BaseModel):
    id: int
    description: str
    image_urls: List[str]  # Ссылки на изображения

    class Config:
        orm_mode = True
