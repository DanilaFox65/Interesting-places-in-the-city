from fastapi import APIRouter
from src.user.router import router as users_router
from src.role.router import router as role_router
from src.admin.router import router as admin_router
from src.tag.router import router as tag_router
from src.place.router import router as place_router
from src.review.router import router as review_router
from src.images.router import router as image_router
from src.story.router import router as story_router


api_router = APIRouter()
api_router.include_router(users_router, tags=["user"])
api_router.include_router(role_router, tags=["role"])
api_router.include_router(admin_router, tags=["admin"])
api_router.include_router(tag_router, tags=["tag"])
api_router.include_router(place_router, tags=["place"])
api_router.include_router(review_router, tags=["review"])
api_router.include_router(image_router, tags=["images"])
api_router.include_router(story_router, tags=["story"])





