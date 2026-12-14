from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import Cookie, Depends, Form, Header, Request, Response

from app.dependencies import get_uow
from app.exceptions import AuthenticationError, CSRFError
from app.interfaces import UnitOfWork

from .cookies import delete_pre_auth_session_cookie, set_pre_auth_session_cookie
from .models import SessionModel, UserModel
from .services import AuthService


def get_auth_service(
    uow: Annotated[UnitOfWork, Depends(get_uow)],
) -> AuthService:
    return AuthService(uow)

async def get_session(
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session_id: Annotated[str | None, Cookie()] = None,
) -> SessionModel | None:
    if session_id is None:
        return None
    session = await svc.get_current_session(session_id)
    return session

async def get_current_session(
    session: Annotated[SessionModel | None, Depends(get_session)],
) -> SessionModel:
    if session is None:
        raise AuthenticationError("Пользователь не залогинен.")
    return session


async def get_csrf_session(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session: Annotated[SessionModel | None, Depends(get_session)],
    pre_auth_session_id: Annotated[str | None, Cookie()] = None,
)-> SessionModel :
    if session:
        print("Вернул авторизованную сессию")
        return session
    if pre_auth_session_id:
        print("Прочитал куки предварительной сессии")
        session = await svc.get_current_session(pre_auth_session_id)
        # имеющаяся анонимная сессия
        if (session is not None) and (session.user_id is None):
            print("Вернул имеющуюся предварительную сессию")
            return session
    session, token = await svc.create_pre_auth_session()
    set_pre_auth_session_cookie(response, token)
    print("создал новую предварительную сессию и записал куки")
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
    session: Annotated[SessionModel, Depends(get_csrf_session)],
    request: Request,
    csrf_form: Annotated[str | None, Form(alias="csrf_token")] = None,
    csrf_header: Annotated[str | None, Header(alias="X-CSRF-Token")]=None,
) -> None:
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    if csrf_form and csrf_header and csrf_form != csrf_header:
        raise CSRFError("Ошибка безопасности формы.")
    token = csrf_form or csrf_header
    if not token:
        raise CSRFError("Ошибка безопасности формы.")
    if not secrets.compare_digest(session.csrf_token, token):
        raise CSRFError("Ошибка безопасности формы.")
