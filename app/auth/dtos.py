from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WebSessionDTO:
    user_id: int
    token_hash: str
    expires_at: datetime
    created_at: datetime
    flash_messages: list
    # TODO не должен быть None
    csrf_token: str | None


@dataclass(frozen=True)
class CredentialsDTO:
    username: str
    password: str


@dataclass(frozen=True)
class SessionToken:
    token: str
    token_hash: str


@dataclass(frozen=True)
class ChangePasswordDTO:
    old_password: str
    new_password: str
