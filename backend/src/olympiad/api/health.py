from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import GetDatabase

Router: APIRouter = APIRouter()


@Router.get("/health")
async def Health_Endpoint(
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, str]:
    """Проверка живости для Docker и мониторинга: приложение и база отвечают."""
    _ = await db.execute(text("SELECT 1"))
    return {"status": "ok"}
