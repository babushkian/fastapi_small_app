from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import Cookie, Depends, HTTPException, status
from app.exceptions import AuthenticationError
from app.dependencies import get_uow
from app.interfaces import UnitOfWork

from .services import AuthService


from .models import UserModel, SessionModel


def get_auth_service(
    uow: Annotated[UnitOfWork, Depends(get_uow)],
) -> AuthService:
    return AuthService(uow)


async def get_current_session(
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session_id: Annotated[str | None, Cookie()] = None,
) -> SessionModel:
    if session_id is None:
        raise AuthenticationError("Пользователь не залогинен.")
    session = await svc.get_current_session(session_id)
    if session is None:
        raise AuthenticationError("Пользователь не залогинен.")
    return session



async def get_optional_current_user(
    session: Annotated[SessionModel, Depends(get_current_session)],
    svc: Annotated[AuthService, Depends(get_auth_service)],
) -> UserModel | None:
    return await svc.get_current_user(session)


async def get_current_user(
    user: Annotated[UserModel | None, Depends(get_optional_current_user)],
) -> UserModel:
    if user is None:
        raise AuthenticationError("Не найден пользователь.")
    return user