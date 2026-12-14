from dataclasses import dataclass, field
from datetime import datetime

from .sessions import create_csrf_token


@dataclass(frozen=True)
class WebSessionDTO:
    token_hash: str
    expires_at: datetime
    created_at: datetime
    csrf_token: str = field(default_factory=create_csrf_token)
    flash_messages: list = field(default_factory=list)
    user_id: int | None = None

@dataclass(frozen=True)
class CredentialsDTO:
    username: str
    password: str


@dataclass(frozen=True)
class ChangePasswordDTO:
    old_password: str
    new_password: str
