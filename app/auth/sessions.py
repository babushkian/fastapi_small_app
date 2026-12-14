import hashlib
import secrets
from dataclasses import dataclass


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class SessionToken:
    token: str
    token_hash: str


def create_session_token() -> SessionToken:
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return SessionToken(token, token_hash)

def create_csrf_token():
    return secrets.token_urlsafe(32)