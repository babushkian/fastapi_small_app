from typing import Annotated

from fastapi import APIRouter, Depends, Form, status, HTTPException, Response, Cookie

from app.auth.schemas import UserRead, LoginUser
from app.auth.services import UserService
from app.dependencies import get_uow
from app.uow import SQLUnitOfWork

from .password import hash_password
from .schemas import RegisterUser
from .sessions import create_session
from .models import UserModel
from .dependencies import get_current_user

router = APIRouter()


@router.post("/register")
async def register_user(
    credentials: Annotated[RegisterUser, Form()],
    uow: Annotated[SQLUnitOfWork, Depends(get_uow)],
) -> dict:
    password = hash_password(credentials.password)
    context = {"password": password}
    user = UserModel(
        username=credentials.username, password_hash=hash_password(credentials.password)
    )
    await uow.users.add(user)
    await uow.commit()

    context.update(create_session())
    return context


@router.post("/login", response_model=UserRead, status_code=status.HTTP_200_OK)
async def login(
    response: Response,
    uow: Annotated[SQLUnitOfWork, Depends(get_uow)],
    credentials: Annotated[LoginUser, Form()],
):
    svc = UserService(uow)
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
        max_age=604800,
    )
    return user


@router.post("/logout")
async def logout(
    response: Response,
    uow: Annotated[SQLUnitOfWork, Depends(get_uow)],
    session_id: str | None = Cookie(default=None),
):
    if session_id is not None:

        svc = UserService(uow)
        await svc.logout(session_id)
        response.delete_cookie(key="session_id")

    return {"message": "Вы вышли из системы"}


@router.get("/current_user", response_model=UserRead, status_code=status.HTTP_200_OK)
async def me(user: Annotated[UserModel, Depends(get_current_user)]):
    return user


@router.get("/users", response_model=list[UserRead], status_code=status.HTTP_200_OK)
async def users_list(uow: Annotated[SQLUnitOfWork, Depends(get_uow)]):
    svc = UserService(uow)
    users = await svc.list()
    return users
