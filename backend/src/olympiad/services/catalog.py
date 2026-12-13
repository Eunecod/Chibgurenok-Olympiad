from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import CAccounts, CDisciplines, COlympiads, CResults


async def ListDisciplines(db: AsyncSession) -> list[dict[str, object]]:
    _rows = (await db.execute(select(CDisciplines))).scalars().all()
    return [{"id": row.ID, "subject": row.Subject, "level": row.Level} for row in _rows]


async def ListResults(
    db: AsyncSession, sSubject: str = "", sLevel: str = ""
) -> list[dict[str, object]]:
    """Результаты с данными аккаунта и дисциплины. Заданные фильтры объединяются по И."""
    Query = (
        select(
            CResults.ID,
            CResults.Assessed,
            CResults.Reply_Body,
            CAccounts.Class,
            CAccounts.Login,
            CDisciplines.Subject,
            CDisciplines.Level,
        )
        .select_from(CResults)
        .join(CAccounts, CAccounts.ID == CResults.Account_ID)
        .join(COlympiads, COlympiads.ID == CResults.Olympiad_ID)
        .join(CDisciplines, CDisciplines.ID == COlympiads.Discipline)
    )
    if sSubject:
        Query = Query.where(CDisciplines.Subject == sSubject)
    if sLevel:
        Query = Query.where(CDisciplines.Level == sLevel)

    return [
        {
            "id": nID,
            "class": sClass,
            "login": sLogin,
            "subject": sSubject,
            "level": sLevel,
            "assessed": nAssessed,
            "reply_body": sReplyBody,
        }
        for nID, nAssessed, sReplyBody, sClass, sLogin, sSubject, sLevel in (
            await db.execute(Query)
        )
        .tuples()
        .all()
    ]
