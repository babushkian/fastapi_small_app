from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response, status

from app.auth.schemas import LoginUser, UserRead, ChangePassword
from app.auth.services import TOKEN_LIFETIME, AuthService

from .cookies import delete_session_cookie, set_session_cookie
from .dependencies import get_auth_service, get_current_user
from .dtos import CredentialsDTO, ChangePasswordDTO
from .models import UserModel
from .schemas import RegisterUser

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    credentials: Annotated[RegisterUser, Form()],
    svc: Annotated[AuthService, Depends(get_auth_service)],
) -> Any:
    data = CredentialsDTO(credentials.username, credentials.password)
    user = await svc.create_user(data)
    return user


@router.post("/login", response_model=UserRead, status_code=status.HTTP_200_OK)
async def login(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    credentials: Annotated[LoginUser, Form()],
):
    data = CredentialsDTO(credentials.username, credentials.password)
    session = await svc.login(data)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    user, token = session
    print(token)
    set_session_cookie(response, token)
    return user


@router.post("/logout")
async def logout(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session_id: Annotated[str | None, Cookie()] = None,
):
    if session_id is not None:
        await svc.logout(session_id)
    delete_session_cookie(response)
    return {"message": "Вы вышли из системы"}


@router.post(
    "/change_password",
    response_model=UserRead,
)
async def change_password(
    response: Response,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    passwords: Annotated[ChangePassword, Form()],
    user: Annotated[UserModel, Depends(get_current_user)],
):
    if passwords.new_password == passwords.old_password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Новый и старый пароли не должны совпадать.",
        )
    data = ChangePasswordDTO(**passwords.model_dump())
    user = await svc.change_password(user.id, data)
    delete_session_cookie(response)
    return user


@router.get("/current_user", response_model=UserRead, status_code=status.HTTP_200_OK)
async def me(user: Annotated[UserModel, Depends(get_current_user)]):
    return user


@router.get("/users", response_model=list[UserRead], status_code=status.HTTP_200_OK)
async def users_list(
    svc: Annotated[AuthService, Depends(get_auth_service)],
):
    users = await svc.list()
    return users
