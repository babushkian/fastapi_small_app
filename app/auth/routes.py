from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response, status

from app.auth.schemas import LoginUser, UserRead
from app.auth.services import TOKEN_LIFETIME, AuthService
from app.dependencies import get_uow
from app.uow import SQLUnitOfWork

from .dependencies import get_current_user, get_auth_service
from .models import UserModel
from .schemas import RegisterUser

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    credentials: Annotated[RegisterUser, Form()],
    svc: Annotated[AuthService, Depends(get_auth_service)],
) -> Any:
    user = await svc.create_user(credentials)
    return user


@router.post("/login", response_model=UserRead, status_code=status.HTTP_200_OK)
async def login(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    credentials: Annotated[LoginUser, Form()],
):
    session = await svc.login(credentials)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    user, token = session
    print(token)
    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=int(TOKEN_LIFETIME.total_seconds()),
    )
    return user


@router.post("/logout")
async def logout(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session_id: str | None = Cookie(default=None),
):
    if session_id is not None:
        await svc.logout(session_id)
        response.delete_cookie(key="session_id")

    return {"message": "Вы вышли из системы"}


@router.get("/current_user", response_model=UserRead, status_code=status.HTTP_200_OK)
async def me(user: Annotated[UserModel, Depends(get_current_user)]):
    return user


@router.get("/users", response_model=list[UserRead], status_code=status.HTTP_200_OK)
async def users_list(svc: Annotated[AuthService, Depends(get_auth_service)],):
    users = await svc.list()
    return users
