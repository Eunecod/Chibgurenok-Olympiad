from dataclasses import dataclass

from fastapi import Depends, Request
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.security import TokenRead
from ..db import CAdmin, GetDatabase

ROLE_USER: str = "user"
ROLE_ADMIN: str = "admin"


@dataclass(frozen=True)
class Principal:
    id: int
    role: str
    payload: dict


def _Unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _ExtractToken(request: Request) -> str | None:
    """Токен берётся из cookie (веб) либо из заголовка Authorization: Bearer (мобильные клиенты)."""
    sToken: str | None = request.cookies.get("access_token")
    if sToken:
        return sToken

    sHeader: str = request.headers.get("Authorization", "")
    sScheme, _, sValue = sHeader.partition(" ")
    if sScheme.lower() == "bearer" and sValue.strip():
        return sValue.strip()
    return None


async def RequireAuthenticated(request: Request) -> Principal:
    Payload: dict = TokenRead(_ExtractToken(request))
    sRole: str = Payload.get("role", "")

    if sRole not in (ROLE_USER, ROLE_ADMIN):
        raise _Unauthorized()

    try:
        nID: int = int(Payload.get("sub"))
    except (TypeError, ValueError):
        raise _Unauthorized()

    return Principal(id=nID, role=sRole, payload=Payload)


async def RequireUser(
    principal: Principal = Depends(RequireAuthenticated),
) -> Principal:
    if principal.role != ROLE_USER:
        raise HTTPException(status_code=403, detail="Forbidden")
    return principal


async def RequireAdmin(
    principal: Principal = Depends(RequireAuthenticated),
    db: AsyncSession = Depends(GetDatabase),
) -> Principal:
    if principal.role != ROLE_ADMIN:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Администратор проверяется по БД на каждый запрос: отзыв доступа действует сразу.
    Admin: CAdmin | None = await db.get(CAdmin, principal.id)
    if Admin is None or not Admin.IsActive():
        raise HTTPException(status_code=403, detail="Forbidden")

    return principal
