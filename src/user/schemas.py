import uuid  # Добавлен импорт uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional  # Для использования Optional для None значений

class UserIn:
    class Create(BaseModel):
        email: str
        password: str
        name: str  # Имя пользователя
        role_id: Optional[int] = None  # Используем Optional для корректной аннотации

    class Login(BaseModel):
        email: str
        password: str


class UserTokenPayload(BaseModel):
    jti: str = Field(default_factory=lambda: str(uuid.uuid4()))  # Импортирован uuid
    user_id: int


class UserOut:
    class Base(BaseModel):
        created_at: datetime
        updated_at: datetime
        deleted_at: Optional[datetime] = None  # Используем Optional для deleted_at
        id: int

    class Create(Base):
        email: str
        name: str  # Имя пользователя
        role_id: Optional[int] = None  # Используем Optional для корректной аннотации

    class Me(Base):
        email: str
        name: str  # Имя пользователя
        role_id: Optional[int] = None  # Используем Optional для корректной аннотации
        refresh_token: str


class TokenResponse(BaseModel):
    user_id: int
    email: str
    name: str  # Имя пользователя
    access_token: Optional[str] = None  # Используем Optional для корректной аннотации
    refresh_token: Optional[str] = None  # Используем Optional для корректной аннотации
    token_type: str
