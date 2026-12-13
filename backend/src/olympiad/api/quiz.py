import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import JsonValue, TypeAdapter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import QUIZ_GRACE_SECONDS
from ..core.clock import CurrentDatestamp, CurrentTimestamp
from ..db import (
    COlympiads,
    CQuizzes,
    CResults,
    CSession,
    CSubscriptions,
    GetDatabase,
)
from ..schemas import SubmitIn
from ..services.scoring import ScoreReply, ZeroReply
from .deps import Principal, RequireUser

Router: APIRouter = APIRouter()
_ReplyAdapter: TypeAdapter[list[dict[str, JsonValue]]] = TypeAdapter(
    list[dict[str, JsonValue]]
)


async def _LoadContext(
    db: AsyncSession, nQuizID: int, nAccount: int
) -> tuple[COlympiads, CQuizzes]:
    """Проверяет, что тест существует, пользователь на него подписан и ещё не сдавал его."""
    Olympiad: COlympiads | None = (
        (await db.execute(select(COlympiads).where(COlympiads.Quiz == nQuizID)))
        .scalars()
        .first()
    )
    Quiz: CQuizzes | None = await db.get(CQuizzes, nQuizID)
    if Olympiad is None or Quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    if (
        await db.execute(
            select(CSubscriptions.ID).where(
                CSubscriptions.Account_ID == nAccount,
                CSubscriptions.Olympiad_ID == Olympiad.ID,
            )
        )
    ).first() is None:
        raise HTTPException(status_code=403, detail="Not subscribed")

    if (
        await db.execute(
            select(CResults.ID).where(
                CResults.Account_ID == nAccount, CResults.Olympiad_ID == Olympiad.ID
            )
        )
    ).first() is not None:
        raise HTTPException(status_code=409, detail="Already submitted")

    return Olympiad, Quiz


async def _FindSession(
    db: AsyncSession, nAccount: int, nOlympiad: int
) -> CSession | None:
    return (
        (
            await db.execute(
                select(CSession).where(
                    CSession.Account_ID == nAccount, CSession.Olympiad_ID == nOlympiad
                )
            )
        )
        .scalars()
        .first()
    )


@Router.get("/quiz/{quiz_id}")
async def Quiz_Endpoint(
    quiz_id: int,
    principal: Annotated[Principal, Depends(RequireUser)],
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    Olympiad, Quiz = await _LoadContext(db, quiz_id, principal.id)

    Session: CSession | None = await _FindSession(db, principal.id, Olympiad.ID)
    nNow: int = CurrentTimestamp()

    if Session is None:
        if Olympiad.Access_Date != CurrentDatestamp():
            raise HTTPException(status_code=403, detail="Quiz is not available today")

        nDuration: int = Olympiad.Passage_Time * 60
        db.add(
            CSession(
                Account_ID=principal.id,
                Olympiad_ID=Olympiad.ID,
                Start=nNow,
                End=nNow + nDuration,
            )
        )
        await db.commit()
        nRemaining: int = nDuration
    else:
        nRemaining = max(Session.End - nNow, 0)

    return {"quiz": json.loads(Quiz.Quiz_Body), "timestamp": nRemaining}


@Router.post("/submit/quiz/{quiz_id}")
async def Quiz_Submit_Endpoint(
    quiz_id: int,
    Data: SubmitIn,
    principal: Annotated[Principal, Depends(RequireUser)],
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    Olympiad, Quiz = await _LoadContext(db, quiz_id, principal.id)

    Session: CSession | None = await _FindSession(db, principal.id, Olympiad.ID)
    if Session is None:
        raise HTTPException(status_code=400, detail="Quiz was not started")

    listUser: list[dict[str, JsonValue]] = [
        item.model_dump() for item in Data.reply_body
    ]

    # Ответы, присланные позже отведённого времени (с учётом допуска), сохраняются, но не оцениваются:
    # администратор может проверить их вручную.
    if CurrentTimestamp() > Session.End + QUIZ_GRACE_SECONDS:
        nAssessed, listBody = 0, ZeroReply(listUser)
    else:
        listCorrect: list[dict[str, JsonValue]] = _ReplyAdapter.validate_json(
            Quiz.Quiz_Reply
        )
        nAssessed, listBody = ScoreReply(listCorrect, listUser)

    db.add(
        CResults(
            Account_ID=principal.id,
            Olympiad_ID=Olympiad.ID,
            Assessed=nAssessed,
            Reply_Body=json.dumps(listBody),
        )
    )
    await db.commit()

    return {}
