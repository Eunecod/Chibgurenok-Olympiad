from asyncio import gather, to_thread

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import CreatePasshash, CredentialGenerator
from ..db import CAccounts, COlympiads, CSubscriptions


async def RegisterAccounts(
    db: AsyncSession, listRows: list, listDisciplines: list[int]
) -> list:
    """Создаёт аккаунты и подписки одной транзакцией.

    listRows - список (school, level, fullname). Возвращает данные для CSV с логинами и паролями.
    """
    listOlympiad: list = list(
        (
            await db.execute(
                select(COlympiads.ID).where(COlympiads.Discipline.in_(listDisciplines))
            )
        )
        .scalars()
        .all()
    )

    listCredential: list = [CredentialGenerator() for _ in listRows]
    # bcrypt медленный и блокирует цикл событий, поэтому хеширование идёт в потоках.
    listHash: list = await gather(
        *(to_thread(CreatePasshash, c["password"]) for c in listCredential)
    )

    listAccount: list = []
    for (sSchool, sLevel, sFullname), Credential, sHash in zip(
        listRows, listCredential, listHash
    ):
        Account: CAccounts = CAccounts(
            School=sSchool,
            Class=sLevel,
            Fullname=sFullname,
            Login=Credential["login"],
            Passhash=sHash,
        )
        db.add(Account)
        listAccount.append(Account)
    await db.flush()

    for Account in listAccount:
        db.add_all(
            CSubscriptions(Account_ID=Account.ID, Olympiad_ID=nOlympiad)
            for nOlympiad in listOlympiad
        )

    await db.commit()

    return [
        {
            "ФИО": sFullname,
            "Логин": Credential["login"],
            "Пароль": Credential["password"],
        }
        for (_, _, sFullname), Credential in zip(listRows, listCredential)
    ]
