from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import hashlib
from datetime import datetime
import logging
from jose import JWTError, jwt

from core.session import get_db, get_settings
from core.settings import AppSettings
from database.models import User
from src.dependencies.authentication import get_current_user
from src.user.auth import create_refresh_token, create_access_token
from src.user.schemas import UserOut, UserIn, TokenResponse

# Настройка логирования
logger = logging.getLogger(__name__)

router = APIRouter()

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import hashlib
import logging
from datetime import datetime, timedelta

from jose import jwt

from core.session import get_db, get_settings
from core.settings import AppSettings
from database.models import User
from src.user.auth import create_refresh_token
from src.user.schemas import UserIn, UserOut

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    '/user/registration',
    response_model=UserOut.Create,
    description="Регистрация нового пользователя системы.",
    summary="Регистрация нового пользователя системы.",
    responses={
        200: {"description": "Пользователь создан"},
        400: {"description": "Ошибка валидации данных"},
        500: {"description": "Ошибка создания пользователя"},
    },
)
async def register(
    user: UserIn.Create,
    db_connect: AsyncSession = Depends(get_db),
    settings: AppSettings = Depends(get_settings)
) -> UserOut.Create:
    logger.info(f"Попытка регистрации пользователя: {user.email}")
    user_data = user.dict()

    # Используем транзакцию
    async with db_connect.begin():
        # Проверка существующего пользователя
        result = await db_connect.execute(select(User).where(User.email == user_data["email"]))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            logger.warning(f"Пользователь с email {user_data['email']} уже существует")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует",
            )

        # Хэшируем пароль
        password_hash = hashlib.sha256(user_data["password"].encode()).hexdigest()

        # Создание нового пользователя
        new_user = User(
            email=user_data["email"],
            password_hash=password_hash,
            name=user_data["name"],
            role_id=user_data["role_id"],
        )

        try:
            db_connect.add(new_user)
            await db_connect.flush()

            # Генерация refresh токена
            refresh_token = create_refresh_token(new_user.id, settings=settings)
            new_user.refresh_token = refresh_token

            await db_connect.flush()
            await db_connect.refresh(new_user)

            logger.info(f"Пользователь {new_user.id} успешно зарегистрирован")

        except Exception as e:
            logger.error(f"Ошибка при создании пользователя: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Ошибка создания пользователя",
            )

    return UserOut.Create(
        created_at=new_user.created_at,
        updated_at=new_user.updated_at,
        deleted_at=new_user.deleted_at,
        id=new_user.id,
        email=new_user.email,
        name=new_user.name,
        role_id=new_user.role_id,
    )


# Авторизация пользователя
@router.post(
    '/user/login',
    response_model=TokenResponse,
    description="Авторизация пользователя.",
    summary="Авторизация пользователя.",
    responses={
        200: {"description": "Успешная авторизация"},
        400: {"description": "Ошибка валидации данных"},
        404: {"description": "Пользователь не найден"},
        500: {"description": "Ошибка авторизации"},
    },
)
async def login(
    user_in: UserIn.Login,
    response: Response,
    db_connect: AsyncSession = Depends(get_db),
    settings: AppSettings = Depends(get_settings)
) -> TokenResponse:
    logger.info(f"Попытка авторизации пользователя: {user_in.email}")
    user_data = user_in.dict()

    # Хэширование пароля
    password_hash = hashlib.sha256(user_data["password"].encode()).hexdigest()

    # Поиск пользователя в базе данных
    user = (
        await db_connect.execute(
            select(User).filter(
                User.email == user_data["email"],
                User.password_hash == password_hash,
            )
        )
    ).scalar()

    if not user:
        logger.warning(f"Пользователь с email {user_data['email']} не найден")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        )

    # Генерация токенов
    access_token = create_access_token(user.id, settings=settings)
    refresh_token = create_refresh_token(user.id, settings=settings)

    # Сохранение refresh токена в базе данных
    user.refresh_token = refresh_token
    db_connect.add(user)
    await db_connect.commit()

    # Установка refresh токена в куки
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=3600,
        secure=True,
        samesite="Lax",
    )

    logger.info(f"Пользователь {user.id} успешно авторизован")
    return TokenResponse(
        user_id=user.id,
        email=user.email,
        name=user.name,
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


# Получение данных о текущем пользователе
@router.post(
    "/user/me",
    response_model=UserOut.Me,
    description="Получение данных о текущем пользователе на основе токена.",
    summary="Получение данных о текущем пользователе.",
)
async def me(
    current_user: User = Depends(get_current_user)
) -> UserOut.Me:
    logger.info(f"Получение данных о пользователе: {current_user.id}")
    return UserOut.Me(
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        deleted_at=current_user.deleted_at,
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        role_id=current_user.role_id,
        refresh_token=current_user.refresh_token,
    )


# Обновление access токена с использованием refresh токена
@router.post(
    "/user/refresh",
    response_model=TokenResponse,
    description="Обновление токена доступа.",
    summary="Обновление токена доступа.",
    responses={
        200: {"description": "Успешное обновление токена"},
        401: {"description": "Невалидный refresh token"},
    },
)
async def refresh(
    response: Response,
    request: Request,
    db_connect: AsyncSession = Depends(get_db),
    settings: AppSettings = Depends(get_settings)
) -> TokenResponse:
    logger.info("Попытка обновления токена")
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        logger.warning("Refresh токен отсутствует в куки")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный refresh token",
        )

    try:
        # Декодирование refresh токена
        payload = jwt.decode(refresh_token, settings.jwt_key, algorithms=[settings.jwt_algorithm])
        user_id = payload.get("user_id")

        # Поиск пользователя в базе данных
        user = (await db_connect.execute(select(User).filter(User.id == user_id))).scalar()
        if not user or user.refresh_token != refresh_token:
            logger.warning("Невалидный refresh токен")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Невалидный refresh token",
            )

        # Генерация новых токенов
        new_access_token = create_access_token(user.id, settings=settings)
        new_refresh_token = create_refresh_token(user.id, settings=settings)

        # Сохранение нового refresh токена в базе данных
        user.refresh_token = new_refresh_token
        db_connect.add(user)
        await db_connect.commit()

        # Установка нового refresh токена в куки
        response.set_cookie(
            key="refresh_token",
            value=new_refresh_token,
            httponly=True,
            max_age=3600,
            secure=True,
            samesite="Lax",
        )

        logger.info(f"Токен для пользователя {user.id} успешно обновлен")
        return TokenResponse(
            user_id=user.id,
            email=user.email,
            name=user.name,
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
        )
    except JWTError:
        logger.error("Ошибка декодирования refresh токена")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный refresh token",
        )
