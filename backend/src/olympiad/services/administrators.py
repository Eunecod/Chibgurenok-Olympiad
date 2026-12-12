from asyncio import to_thread

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import CreatePasshash
from ..db import CAccounts, CAdmin


class LoginTakenError(Exception):
    """Логин уже занят администратором или участником."""


async def CreateAdministrator(
    db: AsyncSession, sFullname: str, sLogin: str, sPassword: str
) -> None:
    bTaken: bool = (
        await db.execute(select(CAdmin.ID).where(CAdmin.Login == sLogin))
    ).first() is not None or (
        await db.execute(select(CAccounts.ID).where(CAccounts.Login == sLogin))
    ).first() is not None
    if bTaken:
        raise LoginTakenError(sLogin)

    sHash: str = await to_thread(CreatePasshash, sPassword)
    db.add(CAdmin(Fullname=sFullname, Login=sLogin, Passhash=sHash, Active="1"))
    await db.commit()
