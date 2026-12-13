from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import QUIZ_GRACE_SECONDS
from ..core.clock import CurrentDatestamp, CurrentTimestamp
from ..db import (
    CDisciplines,
    COlympiads,
    CResults,
    CSession,
    CSubscriptions,
    GetDatabase,
)
from .deps import ROLE_USER, Principal, RequireAuthenticated

Router: APIRouter = APIRouter()


@Router.get("/profile")
async def Profile_Endpoint(
    principal: Annotated[Principal, Depends(RequireAuthenticated)],
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    if principal.role != ROLE_USER:
        return {"payload": principal.payload, "olympiads": []}

    nAccount: int = principal.id
    _rows = (
        (
            await db.execute(
                select(COlympiads, CDisciplines)
                .select_from(CSubscriptions)
                .join(COlympiads, COlympiads.ID == CSubscriptions.Olympiad_ID)
                .join(CDisciplines, CDisciplines.ID == COlympiads.Discipline)
                .where(CSubscriptions.Account_ID == nAccount)
            )
        )
        .tuples()
        .all()
    )

    setDone: set[int] = set(
        (
            await db.execute(
                select(CResults.Olympiad_ID).where(CResults.Account_ID == nAccount)
            )
        ).scalars()
    )
    dictEnd: dict[int, int] = {
        nOlympiad: nEnd
        for nOlympiad, nEnd in (
            await db.execute(
                select(CSession.Olympiad_ID, CSession.End).where(
                    CSession.Account_ID == nAccount
                )
            )
        ).tuples()
    }

    nToday: int = CurrentDatestamp()
    nNow: int = CurrentTimestamp()

    listOlympiad: list[dict[str, object]] = []
    for olympiad, discipline in _rows:
        bActive: bool = olympiad.ID not in setDone and olympiad.Access_Date == nToday
        nEnd = dictEnd.get(olympiad.ID)
        if nEnd is not None and nNow > nEnd + QUIZ_GRACE_SECONDS:
            bActive = False

        listOlympiad.append(
            {
                "discipline": {
                    "subject": discipline.Subject,
                    "level": discipline.Level,
                },
                "quiz": olympiad.Quiz,
                "title": olympiad.Title,
                "describe": olympiad.Describe,
                "access_date": olympiad.Access_Date,
                "passage_time": olympiad.Passage_Time,
                "path_preview": olympiad.Path_Preview,
                "active": int(bActive),
            }
        )

    return {"payload": principal.payload, "olympiads": listOlympiad}
