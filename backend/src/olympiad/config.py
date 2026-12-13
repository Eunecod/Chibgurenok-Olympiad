"""Единая точка конфигурации. Все параметры берутся из переменных окружения."""

import logging
from os import environ
from pathlib import Path
from secrets import token_hex
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

_logger = logging.getLogger("uvicorn.error")


def _GetString(sName: str, sDefault: str = "") -> str:
    sValue: str = environ.get(sName, "").strip()
    return sValue if sValue else sDefault


def _GetInteger(sName: str, nDefault: int) -> int:
    try:
        return int(_GetString(sName, str(nDefault)))
    except ValueError:
        return nDefault


def _GetBoolean(sName: str, bDefault: bool = False) -> bool:
    sValue: str = _GetString(sName)
    if not sValue:
        return bDefault
    return sValue.lower() in ("1", "true", "yes", "on")


def _GetTimezone() -> ZoneInfo | None:
    sName: str = _GetString("TIMEZONE")
    if not sName:
        return None
    try:
        return ZoneInfo(sName)
    except ZoneInfoNotFoundError:
        _logger.warning(
            "Неизвестная TIMEZONE '%s', используется локальное время сервера.", sName
        )
        return None


def _GetSecretKey() -> str:
    sKey: str = _GetString("SECRET_KEY")
    if not sKey:
        _logger.warning(
            "SECRET_KEY не задан: сгенерирован временный ключ, сессии сбросятся при перезапуске."
        )
        return token_hex(32)
    if len(sKey) < 32:
        _logger.warning(
            "SECRET_KEY короче 32 символов, рекомендуется более длинный ключ."
        )
    return sKey


# Приложение
DEBUG: bool = _GetBoolean("DEBUG")
HOST: str = _GetString("HOST", "127.0.0.1")
PORT: int = _GetInteger("PORT", 5000)
CORS_ORIGINS: list[str] = [
    sOrigin.strip()
    for sOrigin in _GetString("CORS_ORIGINS", "http://localhost:8000").split(",")
    if sOrigin.strip()
]
TIMEZONE: ZoneInfo | None = _GetTimezone()

# Хранилища: данные лежат вне пакета, по умолчанию в текущем каталоге запуска.
DATA_DIRECTORY: Path = Path(_GetString("DATA_DIRECTORY", ".")).resolve()
STORAGE_DIRECTORY: Path = Path(
    _GetString("STORAGE_DIRECTORY", str(DATA_DIRECTORY / "storage"))
).resolve()
UPLOAD_DIRECTORY: Path = STORAGE_DIRECTORY / "upload"
# Файлы, поставляемые вместе с кодом (шаблон CSV), - не зависят от тома с данными.
TEMPLATE_CSV: Path = Path(__file__).resolve().parent / "assets" / "template.csv"

_DEFAULT_DATABASE: Path = DATA_DIRECTORY / "database" / "app.db"
DATABASE_URL: str = _GetString(
    "DATABASE_URL", f"sqlite+aiosqlite:///{_DEFAULT_DATABASE.as_posix()}"
)
if DATABASE_URL.endswith(_DEFAULT_DATABASE.as_posix()):
    _DEFAULT_DATABASE.parent.mkdir(parents=True, exist_ok=True)

# Безопасность
SECRET_KEY: str = _GetSecretKey()
JWT_ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = _GetInteger("ACCESS_TOKEN_EXPIRE_MINUTES", 1800)
COOKIE_SECURE: bool = _GetBoolean("COOKIE_SECURE")
LOGIN_MAX_ATTEMPTS: int = _GetInteger("LOGIN_MAX_ATTEMPTS", 5)
LOGIN_BLOCK_SECONDS: int = _GetInteger("LOGIN_BLOCK_SECONDS", 300)

# Ограничения
MAX_UPLOAD_BYTES: int = _GetInteger("MAX_UPLOAD_MB", 20) * 1024 * 1024
MAX_SIGNUP_ROWS: int = _GetInteger("MAX_SIGNUP_ROWS", 500)
QUIZ_GRACE_SECONDS: int = _GetInteger("QUIZ_GRACE_SECONDS", 60)

IMAGE_EXTENSIONS: frozenset[str] = frozenset(
    {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
)
DOCUMENT_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".pdf",
        ".doc",
        ".docx",
        ".odt",
        ".txt",
        ".rtf",
        ".xls",
        ".xlsx",
        ".ppt",
        ".pptx",
        ".zip",
    }
)
