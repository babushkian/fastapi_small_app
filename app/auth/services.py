from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from app.auth import models
from app.auth.schemas import LoginUser, RegisterUser
from app.interfaces import UnitOfWork

from .dtos import WebSessionDTO
from .password import hash_password, verify_password
from .sessions import create_session, hash_token

TOKEN_LIFETIME = timedelta(minutes=5)


class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_user(self, credentials: RegisterUser) -> models.UserModel:
        user = models.UserModel(
            username=credentials.username,
            password_hash=hash_password(credentials.password),
        )
        user = await self.uow.users.add(user)
        await self.uow.commit()
        return user

    async def login(
        self, credentials: LoginUser
    ) -> tuple[models.UserModel, str] | None:
        user = await self.uow.users.get_by_username(credentials.username)
        if (not user) or (user.is_active is False):
            return None
        if not verify_password(credentials.password, user.password_hash):
            return None

        s = create_session()
        session_dto = WebSessionDTO(
            user_id=user.id,
            token_hash=s.token_hash,
            created_at=datetime.now(UTC),
            expires_at=datetime.now(UTC) + TOKEN_LIFETIME,
        )
        await self.uow.users.create_token(session_dto)
        await self.uow.commit()
        return user, s.token

    async def logout(self, token: str) -> None:
        await self.uow.users.delete_token(hash_token(token))
        await self.uow.commit()

    async def get_current_user(self, session_id: str) -> models.UserModel | None:
        session = await self.uow.users.get_session(hash_token(session_id))

        if session is None:
            return None
        print("user_id:", session.user_id)
        user = await self.uow.users.get_active_user(session.user_id)
        print("user:", user)
        return user

    async def list(self) -> Sequence[models.UserModel]:
        return await self.uow.users.list()
