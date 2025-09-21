from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from core.session import get_settings
from src.api import api_router


def get_application() -> FastAPI:
    application = FastAPI(root_path=get_settings().root_path)

    origins = [
        "http://localhost:3000",
        "https://your-react-app.com",
    ]

    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router, prefix="/api")

    return application


app = get_application()