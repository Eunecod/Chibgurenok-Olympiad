from .models import (
    CAccounts,
    CAdmin,
    CDisciplines,
    CMailbox,
    COlympiads,
    CQuizzes,
    CResults,
    CSession,
    CSubscriptions,
)
from .session import CBase, Engine, GetDatabase, SessionFactory


async def InitDatabase() -> None:
    """Создаёт недостающие таблицы. Вызывается при старте приложения."""
    async with Engine.begin() as conn:
        await conn.run_sync(CBase.metadata.create_all)


__all__ = [
    "CBase",
    "Engine",
    "SessionFactory",
    "GetDatabase",
    "InitDatabase",
    "CAccounts",
    "CAdmin",
    "CDisciplines",
    "CMailbox",
    "COlympiads",
    "CQuizzes",
    "CResults",
    "CSession",
    "CSubscriptions",
]
