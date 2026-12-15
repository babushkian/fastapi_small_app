from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from starlette.responses import HTMLResponse

from app.auth.dependencies import PreAuthSessionResult, get_or_create_pre_auth_session
from app.fastapi_instance import templates

router = APIRouter()


@router.get("/", name="homepage", response_class=HTMLResponse)
async def homepage(
    request: Request,
    generic_session: Annotated[
        PreAuthSessionResult, Depends(get_or_create_pre_auth_session)
    ],
):

    return templates.TemplateResponse(
        request,
        "index.html",
        context={"title": "Home", "csrf_token": generic_session.session.csrf_token},
    )
