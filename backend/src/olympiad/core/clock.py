from datetime import datetime, timezone

from ..config import TIMEZONE


def CurrentTimestamp() -> int:
    return int(datetime.now(timezone.utc).timestamp())


def CurrentDatestamp() -> int:
    """Текущая дата в формате YYYYMMDD (в часовом поясе из конфигурации)."""
    return int(datetime.now(TIMEZONE).strftime("%Y%m%d"))
