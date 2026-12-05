import hashlib
import secrets
from dataclasses import dataclass

@dataclass(frozen=True)
class SessionToken:
    token: str
    token_hash: str

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session() -> SessionToken:
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return SessionToken(token, token_hash)
