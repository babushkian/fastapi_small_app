from typing import Annotated, Any
from urllib.parse import urlencode

from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    Form,
    Request,
    Response,
    status,
)
from starlette.responses import HTMLResponse, RedirectResponse

from app.auth.schemas import ChangePassword, LoginUser, UserRead
from app.auth.services import AuthService
from app.fastapi_instance import templates

from .cookies import delete_session_cookie, set_session_cookie
from .dependencies import (
    get_auth_service,
    get_csrf_session,
    get_current_session,
    get_current_user,
    verify_csrf,
)
from .dtos import ChangePasswordDTO, CredentialsDTO
from .models import SessionModel, UserModel
from .schemas import RegisterUser

router = APIRouter()


@router.get(
    "/register",
    name="register_page",
    dependencies=[Depends(verify_csrf)],
    response_class=HTMLResponse,
)
async def register_page(
    request: Request, session: Annotated[SessionModel, Depends(get_csrf_session)]
):
    return templates.TemplateResponse(
        request,
        "auth/register.html",
        context={"title": "Регистрация", "csrf_token": session.csrf_token},
    )


@router.post(
    "/register",
    response_class=RedirectResponse,
    status_code=status.HTTP_303_SEE_OTHER,
)
async def register_user(
    request: Request,
    credentials: Annotated[RegisterUser, Form()],
    svc: Annotated[AuthService, Depends(get_auth_service)],
) -> Any:
    # TODO сделать сравнение двух введенных паролей
    # TODO обработка ошибки, что такой пользователь уже зарегистрирован
    data = CredentialsDTO(credentials.username, credentials.password)
    user = await svc.create_user(data)

    base_url = str(request.url_for("login_page"))
    params = {
        "category": "success",
        "message": f'Пользователь "{user.username}" успешно зарегистрирован.',
    }
    full_url = f"{base_url}?{urlencode(params, doseq=True)}"
    response = RedirectResponse(url=full_url, status_code=status.HTTP_303_SEE_OTHER)
    return response


@router.get("/login", name="login_page", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request, "auth/login.html", context={"title": "Логин"}
    )


@router.post(
    "/login", response_class=RedirectResponse, status_code=status.HTTP_303_SEE_OTHER
)
async def login_post(
    request: Request,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    credentials: Annotated[LoginUser, Form()],
):
    data = CredentialsDTO(credentials.username, credentials.password)
    session_data = await svc.login(data)
    if session_data is None:
        base_url = str(request.url_for("login_page"))
        params = {"category": "error", "message": "Неверные пользователь или пароль."}
        full_url = f"{base_url}?{urlencode(params, doseq=True)}"
        return RedirectResponse(full_url, status_code=status.HTTP_303_SEE_OTHER)

    _, token = session_data
    response = RedirectResponse(
        url=request.url_for("homepage"), status_code=status.HTTP_303_SEE_OTHER
    )
    set_session_cookie(response, token)
    return response


@router.post("/logout")
async def logout(
    request: Request,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    session_id: Annotated[str | None, Cookie()] = None,
):
    if session_id is not None:
        await svc.logout(session_id)
    response = RedirectResponse(
        url=request.url_for("login_page"), status_code=status.HTTP_303_SEE_OTHER
    )
    delete_session_cookie(response)
    return response


# TODO заходить только в авторизованном виде
@router.get(
    "/change_password", name="change_password_page", response_class=HTMLResponse
)
async def change_password_page(
    request: Request, session: Annotated[SessionModel, Depends(get_current_session)]
):
    return templates.TemplateResponse(
        request,
        "auth/change_password.html",
        context={"title": "Изменение пароля", "csrf_token": session.csrf_token},
    )


@router.post(
    "/change_password",
    response_class=RedirectResponse,
    dependencies=[Depends(verify_csrf)],
)
async def change_password(
    request: Request,
    svc: Annotated[AuthService, Depends(get_auth_service)],
    passwords: Annotated[ChangePassword, Form()],
    user: Annotated[UserModel, Depends(get_current_user)],
):
    if passwords.new_password == passwords.old_password:
        base_url = str(request.url_for("change_password_page"))
        params = {
            "category": "error",
            "message": "Новый и старый пароли не должны совпадать.",
        }
        full_url = f"{base_url}?{urlencode(params, doseq=True)}"
        return RedirectResponse(full_url, status_code=status.HTTP_303_SEE_OTHER)

    data = ChangePasswordDTO(**passwords.model_dump())
    user = await svc.change_password(user.id, data)
    response = RedirectResponse(
        url=request.url_for("login_page"), status_code=status.HTTP_303_SEE_OTHER
    )
    delete_session_cookie(response)
    return response


# TODO только для авторизованного пользователя
@router.get("/current_user", response_model=UserRead, status_code=status.HTTP_200_OK)
async def me(user: Annotated[UserModel, Depends(get_current_user)]):
    return user


@router.get("/users", response_model=list[UserRead], status_code=status.HTTP_200_OK)
async def users_list(
    svc: Annotated[AuthService, Depends(get_auth_service)],
):
    users = await svc.list()
    return users
