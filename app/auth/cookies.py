from fastapi import Response

from .services import TOKEN_LIFETIME


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        max_age=int(TOKEN_LIFETIME.total_seconds()),
    )

def delete_session_cookie(response: Response) -> None:
    response.delete_cookie(key="session_id")