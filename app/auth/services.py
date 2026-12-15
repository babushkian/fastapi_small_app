from collections.abc import Sequence
from datetime import UTC, datetime

from app.auth import models
from app.exceptions import AuthenticationError
from app.interfaces import UnitOfWork
from app.settings import settings

from .dtos import ChangePasswordDTO, CredentialsDTO, WebSessionDTO
from .password import hash_password, verify_password
from .sessions import create_session_token, hash_token


class AuthService:
    """Сервис для аутентификации и управления пользователями."""

    def __init__(self, uow: UnitOfWork):
        """Инициализация сервиса через unit of work."""
        self.uow = uow

    async def create_user(self, credentials: CredentialsDTO) -> models.UserModel:
        """Создаёт нового пользователя с хэшем пароля."""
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

    async def login(self, credentials: CredentialsDTO, token_hash: str) -> bool:
        """Авторизует пользователя, создаёт сессию и возвращает пользователя с токеном."""
        user = await self.uow.users.get_by_username(credentials.username)
        if (not user) or (user.is_active is False):
            return False
        if not verify_password(credentials.password, user.password_hash):
            return False

        now = datetime.now(UTC)
        session_dto = WebSessionDTO(
            user_id=user.id,
            token_hash=token_hash,
            created_at=now,
            expires_at=now + settings.session_lifetime,
        )
        await self.uow.sessions.create_session(session_dto)
        await self.uow.commit()
        return True

    async def create_pre_auth_session(self, token_hash: str) -> models.SessionModel:
        now = datetime.now(UTC)
        session_dto = WebSessionDTO(
            token_hash=token_hash,
            created_at=now,
            expires_at=now + settings.pre_auth_session_lifetime,
        )
        session = await self.uow.sessions.create_session(session_dto)
        await self.uow.commit()
        return session

    async def logout(self, token: str) -> None:
        """Завершает сессию по токену."""
        await self.uow.sessions.delete_session(hash_token(token))
        await self.uow.commit()

    async def get_current_session(self, session_id: str) -> models.SessionModel | None:
        """Возвращает валидную сессию по токену."""
        return await self.uow.sessions.get_valid(hash_token(session_id))

    async def get_current_user(self, session: models.SessionModel) -> models.UserModel:
        """Возвращает активного пользователя по сессии.
        У авторизованной сессии всегда есть пользователь.
        """
        # TODO нало явно передавать объект авторизованной сессии, а не модель, у которой не ясно, есть пользователь или нет.
        user = await self.uow.users.get(session.user_id)
        if user is None:
            raise ValueError("Не найден пользователь!")
        if not user.is_active:
            raise ValueError(f"Пользователь {user.username} отключен.")
        return user

    async def list(self) -> Sequence[models.UserModel]:
        """Возвращает всех пользователей."""

        return await self.uow.users.list()

    async def change_password(
        self, user_id: int, passwords: ChangePasswordDTO
    ) -> models.UserModel:
        """Меняет пароль пользователя и инвалидирует все сессии данного пользователя."""
        user = await self.uow.users.get(user_id)
        if user is None:
            raise AuthenticationError(f"Не обнаружен пользователь {user_id}.")
        if not user.is_active:
            raise AuthenticationError("Пользователь отключен.")
        if not verify_password(passwords.old_password, user.password_hash):
            raise AuthenticationError("Ошибочный текущий пароль пароль.")
        user.password_hash = hash_password(passwords.new_password)
        now = datetime.now(UTC)
        user.created_at = now
        user.expires_at = now + settings.password_lifetime

        await self.uow.sessions.delete_by_user_id(user.id)
        await self.uow.commit()
        return user
