import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import (
    CDisciplines,
    COlympiads,
    CQuizzes,
    CResults,
    GetDatabase,
)
from ..schemas import (
    AdministratorIn,
    DisciplineIn,
    OlympiadCreateIn,
    ReplyUpdateIn,
)
from ..services.administrators import CreateAdministrator, LoginTakenError
from ..services.catalog import ListDisciplines, ListResults
from .deps import RequireAdmin

Router: APIRouter = APIRouter(prefix="/admin", dependencies=[Depends(RequireAdmin)])


@Router.post("/create/discipline")
async def Create_Discipline_Endpoint(
    Data: DisciplineIn, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    db.add(CDisciplines(Subject=Data.subject, Level=Data.level))
    await db.commit()

    return {"disciplines": await ListDisciplines(db)}


@Router.post("/create/olympiad")
async def Create_Olympiad_Endpoint(
    Data: OlympiadCreateIn, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    if await db.get(CDisciplines, Data.olympiad.discipline) is None:
        raise HTTPException(status_code=404, detail="Discipline not found")

    listBody: list[dict[str, object]] = [
        {
            "id": question.id,
            "type": question.type,
            "score": question.score,
            "issue": question.issue,
            "image": question.image.name,
            "options": [
                {"id": option.id, "text": option.text} for option in question.options
            ],
        }
        for question in Data.questions
    ]
    listReply: list[dict[str, object]] = [
        {"id": question.id, "score": question.score, "correct": question.correct}
        for question in Data.questions
    ]

    Quiz: CQuizzes = CQuizzes(
        Quiz_Body=json.dumps(listBody), Quiz_Reply=json.dumps(listReply)
    )
    db.add(Quiz)
    await db.flush()

    _olympiad = Data.olympiad
    db.add(
        COlympiads(
            Title=_olympiad.title,
            Discipline=_olympiad.discipline,
            Describe=_olympiad.describe,
            Passage_Time=_olympiad.passage_time,
            Access_Date=_olympiad.access_date,
            Path_Preview=_olympiad.image.name,
            Document=_olympiad.document.name,
            Quiz=Quiz.ID,
        )
    )
    await db.commit()

    return {}


@Router.get("/result")
async def Get_Result_Endpoint(
    db: Annotated[AsyncSession, Depends(GetDatabase)],
    subject: Annotated[str, Query()] = "",
    level: Annotated[str, Query()] = "",
) -> dict[str, object]:
    return {"results": await ListResults(db, subject, level)}


@Router.get("/get/reply/{result_id}")
async def Get_Reply_Endpoint(
    result_id: int, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    Result: CResults | None = await db.get(CResults, result_id)
    if Result is None:
        raise HTTPException(status_code=404, detail="Result not found")

    Olympiad: COlympiads | None = await db.get(COlympiads, Result.Olympiad_ID)
    Quiz: CQuizzes | None = await db.get(CQuizzes, Olympiad.Quiz) if Olympiad else None
    if Quiz is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    return {
        "quiz_body": json.loads(Quiz.Quiz_Body),
        "reply_body": json.loads(Result.Reply_Body or "[]"),
    }


@Router.post("/update/reply/{result_id}")
async def Update_Reply_Endpoint(
    result_id: int,
    Data: ReplyUpdateIn,
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    Result: CResults | None = await db.get(CResults, result_id)
    if Result is None:
        raise HTTPException(status_code=404, detail="Result not found")

    listBody: list[dict[str, object]] = [
        {"id": item.id, "answer": item.answer, "point": item.point or 0}
        for item in Data.reply_body
    ]
    Result.Reply_Body = json.dumps(listBody)
    Result.Assessed = sum(item.point or 0 for item in Data.reply_body)
    await db.commit()

    return {}


@Router.post("/create/administrator")
async def Create_Administrator_Endpoint(
    Data: AdministratorIn, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    try:
        await CreateAdministrator(db, Data.fullname, Data.login, Data.password)
    except LoginTakenError:
        raise HTTPException(status_code=409, detail="Login already taken") from None

    return {}
