from fastapi import Response

from app.settings import settings

def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=int(settings.session_lifetime.total_seconds()),
    )

def delete_session_cookie(response: Response) -> None:
    response.delete_cookie(key="session_id")
    
    
def set_pre_auth_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="pre_auth_session_id",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=int(settings.pre_auth_session_lifetime.total_seconds()),
    )

def delete_pre_auth_session_cookie(response: Response) -> None:
    response.delete_cookie(key="pre_auth_session_id")