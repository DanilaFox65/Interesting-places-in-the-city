from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from datetime import datetime

from core.session import get_db
from database.models import Story
from src.story.schemas import StoryCreate, StoryOut, StoryWithImagesOut
from typing import List

router = APIRouter(prefix="/story", tags=["story"])

# Создать историю
@router.post("/", response_model=StoryOut)
async def create_story(
        story_data: StoryCreate,
        db: AsyncSession = Depends(get_db)
):
    try:
        story = Story(
            description=story_data.description,
            images=story_data.images,  # Сохраняем ссылки на изображения
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.add(story)
        await db.commit()
        await db.refresh(story)
        return story
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Story creation failed: {str(e)}")


@router.get("/{story_id}/", response_model=StoryWithImagesOut)
async def get_story_with_images(
        story_id: int,
        db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(select(Story).where(Story.id == story_id))
        story = result.scalars().first()

        if not story:
            raise HTTPException(status_code=404, detail="Story not found")

        return StoryWithImagesOut.from_orm(story)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Получить все истории
@router.get("/", response_model=List[StoryWithImagesOut])
async def get_all_stories(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Story))
        stories = result.scalars().all()
        return [StoryWithImagesOut.from_orm(story) for story in stories]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# Удалить историю
@router.delete("/{story_id}/")
async def delete_story(
        story_id: int,
        db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(select(Story).where(Story.id == story_id))
        story = result.scalars().first()

        if not story:
            raise HTTPException(status_code=404, detail="Story not found")

        await db.delete(story)
        await db.commit()
        return {"message": "Story deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting story: {str(e)}")
