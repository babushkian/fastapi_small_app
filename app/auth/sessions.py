import secrets
import hashlib


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_session():
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return {"token": token, "token_hash": token_hash}
