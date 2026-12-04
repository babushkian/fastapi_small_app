from collections.abc import Sequence
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .dtos import WebSessionDTO
from .models import SessionModel, UserModel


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
        self.session.add(user)
        await self.session.flush()
        return user

    async def create_token(self, session_dto: WebSessionDTO) -> None:
        session =  SessionModel(**asdict(session_dto))
        self.session.add(session)


    async def list(self) -> Sequence[UserModel]:
        stmt = select(UserModel)
        result = await self.session.execute(stmt)
        return result.scalars().all()



