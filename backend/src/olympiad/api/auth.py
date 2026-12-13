from asyncio import to_thread
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    COOKIE_SECURE,
    LOGIN_BLOCK_SECONDS,
    LOGIN_MAX_ATTEMPTS,
)
from ..core.security import CompareDummy, ComparePassword, TokenCreate
from ..db import CAccounts, CAdmin, GetDatabase
from ..schemas import SignupCsvIn, SignupIn
from ..services.rate_limiter import RateLimiter
from ..services.registration import RegisterAccounts
from .deps import ROLE_ADMIN, ROLE_USER, Principal, RequireAuthenticated

Router: APIRouter = APIRouter()
Limiter: RateLimiter = RateLimiter(LOGIN_MAX_ATTEMPTS, LOGIN_BLOCK_SECONDS)

_COOKIE_NAME: str = "access_token"


async def _Authenticate(
    db: AsyncSession, sLogin: str, sPassword: str
) -> tuple[str, int, str] | None:
    """Возвращает (роль, id, ФИО) либо None. Время ответа не зависит от существования логина."""
    for account in (
        await db.execute(select(CAccounts).where(CAccounts.Login == sLogin))
    ).scalars():
        if await to_thread(ComparePassword, sPassword, account.Passhash):
            return ROLE_USER, account.ID, account.Fullname

    for admin in (
        await db.execute(select(CAdmin).where(CAdmin.Login == sLogin))
    ).scalars():
        if (
            await to_thread(ComparePassword, sPassword, admin.Passhash)
            and admin.IsActive()
        ):
            return ROLE_ADMIN, admin.ID, admin.Fullname

    await to_thread(CompareDummy, sPassword)
    return None


@Router.post("/login")
async def Login_Endpoint(
    response: Response,
    Data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(GetDatabase)],
) -> dict[str, object]:
    sKey: str = Data.username.strip().lower()
    if Limiter.IsBlocked(sKey):
        raise HTTPException(
            status_code=429, detail="Too many attempts, try again later"
        )

    Found = await _Authenticate(db, Data.username, Data.password)
    if Found is None:
        Limiter.Fail(sKey)
        raise HTTPException(status_code=401, detail="Invalid login or password")

    Limiter.Reset(sKey)
    sRole, nID, sFullname = Found
    sToken: str = TokenCreate({"fullname": sFullname}, nID, sRole)
    response.set_cookie(
        key=_COOKIE_NAME,
        value=sToken,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        samesite="lax",
        secure=COOKIE_SECURE,
    )

    return {
        "autorized": True,
        "grand": sRole == ROLE_ADMIN,
        "access_token": sToken,
        "token_type": "bearer",
    }


@Router.get("/logout")
async def Logout_Endpoint(response: Response) -> dict[str, object]:
    response.delete_cookie(
        key=_COOKIE_NAME, httponly=True, samesite="lax", secure=COOKIE_SECURE
    )
    return {}


@Router.get("/protected")
async def Protected_Endpoint(
    _principal: Annotated[Principal, Depends(RequireAuthenticated)],
) -> dict[str, object]:
    return {"session": True}


@Router.get("/admin/verification")
async def Protected_Admin_Endpoint(
    principal: Annotated[Principal, Depends(RequireAuthenticated)],
) -> dict[str, object]:
    return {"session": principal.role == ROLE_ADMIN}


@Router.post("/signup")
async def Signup_Endpoint(
    Data: SignupIn, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    listUser: list[dict[str, str]] = await RegisterAccounts(
        db,
        [(Data.school, Data.level, Data.fullname)],
        [s.id for s in Data.subscribers],
    )
    return {"signup_csv": listUser}


@Router.post("/signup/csv")
async def SignupCSV_Endpoint(
    Data: SignupCsvIn, db: Annotated[AsyncSession, Depends(GetDatabase)]
) -> dict[str, object]:
    listRows: list[tuple[str, str, str]] = [
        (row.school, row.level, row.fullname) for row in Data.CSV
    ]
    listUser: list[dict[str, str]] = await RegisterAccounts(
        db, listRows, [s.id for s in Data.subscribers]
    )
    return {"signup_csv": listUser}
