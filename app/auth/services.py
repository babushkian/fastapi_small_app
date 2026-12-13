from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from app.auth import models
from app.exceptions import AuthenticationError
from app.interfaces import UnitOfWork
from app.settings import settings

from .dtos import ChangePasswordDTO, CredentialsDTO, WebSessionDTO
from .password import hash_password, verify_password
from .sessions import create_session, get_csrf_token, hash_token


class AuthService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_user(self, credentials: CredentialsDTO) -> models.UserModel:
        now = datetime.now(UTC)
        user = models.UserModel(
            username=credentials.username,
            password_hash=hash_password(credentials.password),
            created_at=now,
            expires_at=now + settings.password_lifetime,
        )
        user = await self.uow.users.add(user)
        await self.uow.commit()
        return user

    async def login(
        self, credentials: CredentialsDTO
    ) -> tuple[models.UserModel, str] | None:
        user = await self.uow.users.get_by_username(credentials.username)
        if (not user) or (user.is_active is False):
            return None
        if not verify_password(credentials.password, user.password_hash):
            return None

        s = create_session()
        now = datetime.now(UTC)
        session_dto = WebSessionDTO(
            user_id=user.id,
            token_hash=s.token_hash,
            created_at=now,
            expires_at=now + settings.session_lifetime,
            flash_messages=[],
            csrf_token=get_csrf_token()

        )
        await self.uow.sessions.create_token(session_dto)
        await self.uow.commit()
        return user, s.token

    async def logout(self, token: str) -> None:
        await self.uow.sessions.delete_token(hash_token(token))
        await self.uow.commit()

    async def get_current_session(self, session_id: str) -> models.SessionModel | None:
        return await self.uow.sessions.get_valid(hash_token(session_id))

    async def get_current_user(
        self, session: models.SessionModel
    ) -> models.UserModel | None:
        user = await self.uow.users.get_active_user(session.user_id)
        return user

    async def list(self) -> Sequence[models.UserModel]:
        return await self.uow.users.list()

    async def change_password(
        self, user_id: int, passwords: ChangePasswordDTO
    ) -> models.UserModel:
        user = await self.uow.users.get(user_id)
        if user is None:
            raise AuthenticationError(f"Не обнаружен пользователь {user_id}.")
        if not user.is_active:
            raise AuthenticationError("Пользователь отключен.")
        if not verify_password(passwords.old_password, user.password_hash):
            raise AuthenticationError("Ошибочный текущий пароль пароль.")
        user.password_hash = hash_password(passwords.new_password)

        await self.uow.sessions.delete_by_user_id(user.id)
        await self.uow.commit()
        return user
