import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class adminUserUpdate(BaseModel):
    email: str | None
    password: str | None
    name: str | None  # Имя пользователя (опционально)
    role_id: int | None  # Роль пользователя (опционально)


class adminInfo(BaseModel):
    email: str
    name: str  # Имя пользователя
    role_id: int | None  # Роль пользователя


class adminUserBase(BaseModel):
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None
    id: int


class adminUserOut(adminUserBase):
    email: str
    name: str  # Имя пользователя
    role_id: int | None
