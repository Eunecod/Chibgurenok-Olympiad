from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from ..config import DATABASE_URL


class CBase(DeclarativeBase):
    pass


Engine: AsyncEngine = create_async_engine(DATABASE_URL, echo=False)
SessionFactory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    Engine, expire_on_commit=False
)


async def GetDatabase() -> AsyncIterator[AsyncSession]:
    """FastAPI-зависимость: одна сессия БД на запрос."""
    async with SessionFactory() as _session:
        yield _session
