from __future__ import annotations

import secrets
from typing import TYPE_CHECKING, Annotated

from fastapi import Cookie, Depends, Form, Header, Request

from app.dependencies import get_uow
from app.exceptions import AuthenticationError, CSRFError
from app.interfaces import UnitOfWork

from .models import SessionModel, UserModel
from .services import AuthService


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


async def verify_csrf(
    session: Annotated[SessionModel, Depends(get_current_session)],
    request: Request,
    csrf_form: Annotated[str | None, Form(alias="csrf_token")] = None,
    csrf_header: Annotated[str | None, Header(alias="X-CSRF-Token")]=None,
) -> None:
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    token = csrf_form or csrf_header
    if not token:
        raise CSRFError("Ошибка безопасности формы.")
    if not secrets.compare_digest(session.csrf_token, token):
        raise CSRFError("Ошибка безопасности формы.")
