from collections.abc import Sequence
from dataclasses import asdict
from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import AlreadyExistsError

from .dtos import WebSessionDTO
from .models import SessionModel, UserModel


class AuthRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_session(self, session_dto: WebSessionDTO) -> SessionModel:
        session = SessionModel(**asdict(session_dto))
        self.session.add(session)
        await self.session.flush()
        return session

    async def delete_session(self, token_hash: str) -> None:
        await self.session.execute(
            delete(SessionModel).where(SessionModel.token_hash == token_hash)
        )

    async def get_valid(self, session_hash: str) -> SessionModel | None:
        stmt = select(SessionModel).where(
            SessionModel.token_hash == session_hash,
            SessionModel.expires_at > datetime.now(UTC),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> SessionModel | None:
        stmt = select(SessionModel).where(SessionModel.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()



    async def delete(self, session_id: int) -> None:
        stmt = delete(SessionModel).where(SessionModel.id == session_id)
        await self.session.execute(stmt)

    async def delete_expired(self) -> None:
        stmt = delete(SessionModel).where(SessionModel.expires_at < datetime.now(UTC))
        await self.session.execute(stmt)

    async def delete_by_user_id(self, user_id: int) -> None:
        stmt = delete(SessionModel).where(SessionModel.user_id == user_id)
        await self.session.execute(stmt)


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, user_id: int) -> UserModel | None:
        return await self.session.get(UserModel, user_id)

    async def get_by_username(self, username: str) -> UserModel | None:
        stmt = select(UserModel).filter_by(username=username)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def add(self, user: UserModel) -> UserModel:
        existing_user = await self.get_by_username(user.username)
        if existing_user:
            raise AlreadyExistsError(f"Пользователь {user.username} уже существует!")
        try:
            self.session.add(user)
            await self.session.flush()
        except IntegrityError:
            raise AlreadyExistsError(f"Пользователь {user.username} уже существует!")

        return user

    async def get_active_user(self, user_id: int) -> UserModel | None:
        usr_res = await self.session.execute(
            select(UserModel).where(
                UserModel.id == user_id, UserModel.is_active.is_(True)
            )
        )
        user = usr_res.scalar_one_or_none()
        return user

    async def list(self) -> Sequence[UserModel]:
        stmt = select(UserModel)
        result = await self.session.execute(stmt)
        return result.scalars().all()
