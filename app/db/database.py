from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.settings import settings

engine = create_async_engine(settings.database_url, echo=False, future=True)
async_session = async_sessionmaker[AsyncSession](
    bind=engine, expire_on_commit=False, class_=AsyncSession
)


