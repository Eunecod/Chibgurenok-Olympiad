from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import GetDatabase
from ..services.catalog import ListResults

Router: APIRouter = APIRouter()


@Router.get("/result")
async def Result_Endpoint(db: AsyncSession = Depends(GetDatabase)) -> dict:
    # Публичный список: без id результата и без ответов участников.
    listResult: list = [
        {key: row[key] for key in ("class", "login", "subject", "level", "assessed")}
        for row in await ListResults(db)
    ]
    return {"results": listResult}
