"""Пароли, JWT-токены и генерация учётных данных."""

from functools import cache
from secrets import choice
from string import ascii_letters, digits

from bcrypt import checkpw, gensalt, hashpw
from jwt import PyJWTError, decode, encode  # pyright: ignore[reportUnknownVariableType]

from ..config import ACCESS_TOKEN_EXPIRE_MINUTES, JWT_ALGORITHM, SECRET_KEY
from .clock import CurrentTimestamp

# --- Пароли ----------------------------------------------------------------

# bcrypt учитывает только первые 72 байта пароля; обрезаем явно, чтобы поведение
# не зависело от версии библиотеки.
_BCRYPT_MAX_BYTES = 72


def _Encode(sPassword: str) -> bytes:
    return sPassword.encode("utf-8")[:_BCRYPT_MAX_BYTES]


def CreatePasshash(sPassword: str) -> str:
    return hashpw(_Encode(sPassword), gensalt()).decode("utf-8")


def ComparePassword(sPassword: str, sPasshash: str | None) -> bool:
    if not sPasshash:
        return False
    try:
        return checkpw(_Encode(sPassword), sPasshash.encode("utf-8"))
    except ValueError:
        return False


@cache
def _DummyHash() -> str:
    return CreatePasshash("dummy-password")


def CompareDummy(sPassword: str) -> None:
    """Выполняет сравнение с заведомо неверным хешем, чтобы время ответа
    не выдавало существование логина."""
    _ = ComparePassword(sPassword, _DummyHash())


# --- Токены ----------------------------------------------------------------


def TokenCreate(
    Data: dict[str, str],
    nSub: int,
    sRole: str,
    nExp: int = ACCESS_TOKEN_EXPIRE_MINUTES,
) -> str:
    nNow: int = CurrentTimestamp()
    Payload: dict[str, object] = {
        "usr": Data,
        "sub": str(nSub),
        "role": sRole,
        "iat": nNow,
        "exp": nNow + nExp * 60,
    }

    return encode(Payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def TokenRead(sToken: str | None) -> dict[str, object]:
    """Возвращает полезную нагрузку токена или пустой словарь, если токен недействителен."""
    if not sToken:
        return {}

    try:
        return decode(
            sToken,
            SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
    except PyJWTError:
        return {}


# --- Учётные данные --------------------------------------------------------

LOGIN_LENGTH = 10
PASSWORD_LENGTH = 15

_CHARACTERS: str = ascii_letters + digits


def CredentialGenerator() -> dict[str, str]:
    sLogin: str = "".join(choice(_CHARACTERS) for _ in range(LOGIN_LENGTH))
    sPassword: str = "".join(choice(_CHARACTERS) for _ in range(PASSWORD_LENGTH))

    return {"login": sLogin, "password": sPassword}
