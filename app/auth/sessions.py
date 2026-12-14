import hashlib
import secrets

from app.auth.dtos import SessionToken


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session_token() -> SessionToken:
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return SessionToken(token, token_hash)

def create_csrf_token():
    return secrets.token_urlsafe(32)