from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import Cookie, Depends, HTTPException, status
from app.exceptions import AuthenticationError
from app.dependencies import get_uow
from app.interfaces import UnitOfWork

from .services import AuthService

if TYPE_CHECKING:
    from .models import UserModel


async def get_current_user(
    uow: Annotated[UnitOfWork, Depends(get_uow)],
    session_id: Annotated[str | None, Cookie()] = None,
) -> UserModel:
    if session_id is None:
        raise AuthenticationError("Пользователь не залогинен.")
    svc = AuthService(uow)
    user = await svc.get_current_user(session_id)
    if user is None:
        raise AuthenticationError("Не найден пользователь.")
    return user


async def get_auth_service(
    uow: Annotated[UnitOfWork, Depends(get_uow)],
) -> AuthService:
    svc = AuthService(uow)
    return svc
