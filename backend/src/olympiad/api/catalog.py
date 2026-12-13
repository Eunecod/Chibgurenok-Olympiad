from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import CDisciplines, COlympiads, GetDatabase
from ..services.catalog import ListDisciplines

Router: APIRouter = APIRouter()


@Router.get("/get/olympiads")
async def Get_Olympiads_Endpoint(
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    _rows = (
        (
            await db.execute(
                select(COlympiads, CDisciplines).join(
                    CDisciplines, CDisciplines.ID == COlympiads.Discipline
                )
            )
        )
        .tuples()
        .all()
    )

    return {
        "olympiads": [
            {
                "discipline": {
                    "subject": discipline.Subject,
                    "level": discipline.Level,
                },
                "title": olympiad.Title,
                "describe": olympiad.Describe,
                "access_date": olympiad.Access_Date,
                "passage_time": olympiad.Passage_Time,
                "path_preview": olympiad.Path_Preview,
                "document": olympiad.Document,
            }
            for olympiad, discipline in _rows
        ]
    }


@Router.get("/get/disciplines")
async def Get_Disciplines_Endpoint(
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    return {"disciplines": await ListDisciplines(db)}
