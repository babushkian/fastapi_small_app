from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WebSessionDTO:
    user_id: int
    token_hash: str
    expires_at: datetime
    created_at: datetime