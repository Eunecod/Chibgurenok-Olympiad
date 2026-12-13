from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import GetDatabase
from ..services.catalog import ListResults

Router: APIRouter = APIRouter()


@Router.get("/result")
async def Result_Endpoint(
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    # Публичный список: без id результата и без ответов участников.
    listResult: list[dict[str, object]] = [
        {key: row[key] for key in ("class", "login", "subject", "level", "assessed")}
        for row in await ListResults(db)
    ]
    return {"results": listResult}
