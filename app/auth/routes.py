from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response, status, Request

from app.auth.schemas import LoginUser, UserRead, ChangePassword
from app.auth.services import TOKEN_LIFETIME, AuthService

from .cookies import delete_session_cookie, set_session_cookie
from .dependencies import get_auth_service, get_current_user
from .dtos import CredentialsDTO, ChangePasswordDTO
from .models import UserModel
from .schemas import RegisterUser
from starlette.responses import HTMLResponse, RedirectResponse
from app.fastapi_instance import templates
router = APIRouter()

@router.get("/register", response_class=HTMLResponse)
async def register_get(request:Request):
    return templates.TemplateResponse(request, "auth/register.html", context={"title":"Регистрация"})

@router.post("/register", response_class=RedirectResponse,status_code=status.HTTP_303_SEE_OTHER)
async def register_user(
    credentials: Annotated[RegisterUser, Form()],
    svc: Annotated[AuthService, Depends(get_auth_service)],
) -> Any:
    # TODO сделать сравнение двух введенных паролей
    data = CredentialsDTO(credentials.username, credentials.password)
    await svc.create_user(data)
    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    return response

@router.get("/login", response_class=HTMLResponse)
async def login_get(request:Request):
    return templates.TemplateResponse(request, "auth/login.html", context= {"title":"Логин"})

@router.post("/login", response_class=RedirectResponse,status_code=status.HTTP_303_SEE_OTHER)
async def login_post(
    svc: Annotated[AuthService, Depends(get_auth_service)],
    credentials: Annotated[LoginUser, Form()],
):
    data = CredentialsDTO(credentials.username, credentials.password)
    session = await svc.login(data)
    if session is None:
        # TODO заменить на страницу
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    user, token = session
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    set_session_cookie(response, token)
    return response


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
