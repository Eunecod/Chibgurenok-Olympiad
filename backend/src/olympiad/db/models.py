"""Таблицы БД. Имена таблиц и колонок сохранены для совместимости с существующей базой.

Колонки в схеме допускают NULL (как в исходной базе), но приложение всегда записывает
в них значения, поэтому в аннотациях они объявлены без Optional.
"""

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, MappedColumn, mapped_column

from .session import CBase


def _PrimaryKey() -> MappedColumn[int]:
    return mapped_column(
        Integer, nullable=True, unique=True, primary_key=True, autoincrement=True
    )


class CAccounts(CBase):
    __tablename__: str = "Accounts"

    ID: Mapped[int] = _PrimaryKey()
    School: Mapped[str] = mapped_column(Text, nullable=True)
    Class: Mapped[str] = mapped_column(Text, nullable=True)
    Fullname: Mapped[str] = mapped_column(Text, nullable=True)
    Login: Mapped[str] = mapped_column(Text, nullable=True)
    Passhash: Mapped[str] = mapped_column(Text, nullable=True)


class CAdmin(CBase):
    __tablename__: str = "Admin"

    ID: Mapped[int] = _PrimaryKey()
    Fullname: Mapped[str] = mapped_column(Text, nullable=True)
    Login: Mapped[str] = mapped_column(Text, nullable=True)
    Passhash: Mapped[str] = mapped_column(Text, nullable=True)
    # Устарело: подпись заменена ролью в JWT, колонка оставлена ради совместимости схемы.
    Key: Mapped[str | None] = mapped_column(Text, nullable=True)
    Active: Mapped[str | None] = mapped_column(Text, nullable=True, default=1)

    def IsActive(self) -> bool:
        return str(self.Active).strip().lower() in ("1", "true")


class CDisciplines(CBase):
    __tablename__: str = "Disciplines"

    ID: Mapped[int] = _PrimaryKey()
    Subject: Mapped[str] = mapped_column(Text, nullable=True)
    Level: Mapped[str] = mapped_column(Text, nullable=True)


class CMailbox(CBase):
    __tablename__: str = "Mailbox"

    ID: Mapped[int] = _PrimaryKey()
    Name: Mapped[str] = mapped_column(Text, nullable=True)
    Email: Mapped[str] = mapped_column(Text, nullable=True)
    Message: Mapped[str] = mapped_column(Text, nullable=True)
    IsRead: Mapped[int] = mapped_column(Integer, nullable=True, default=0)


class CQuizzes(CBase):
    __tablename__: str = "Quizzes"

    ID: Mapped[int] = _PrimaryKey()
    Quiz_Body: Mapped[str] = mapped_column(Text, nullable=True)
    Quiz_Reply: Mapped[str] = mapped_column(Text, nullable=True)


class COlympiads(CBase):
    __tablename__: str = "Olympiads"

    ID: Mapped[int] = _PrimaryKey()
    Discipline: Mapped[int] = mapped_column(
        Integer, ForeignKey("Disciplines.ID"), nullable=True
    )
    Passage_Time: Mapped[int] = mapped_column(Integer, nullable=True)
    Access_Date: Mapped[int] = mapped_column(Integer, nullable=True)
    Quiz: Mapped[int] = mapped_column(Integer, ForeignKey("Quizzes.ID"), nullable=True)
    Title: Mapped[str] = mapped_column(Text, nullable=True)
    Describe: Mapped[str] = mapped_column(Text, nullable=True)
    Path_Preview: Mapped[str] = mapped_column(Text, nullable=True)
    Document: Mapped[str] = mapped_column(Text, nullable=True)


class CResults(CBase):
    __tablename__: str = "Results"

    ID: Mapped[int] = _PrimaryKey()
    Account_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Accounts.ID"), nullable=True
    )
    Olympiad_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Olympiads.ID"), nullable=True
    )
    Assessed: Mapped[int] = mapped_column(Integer, nullable=True)
    Reply_Body: Mapped[str | None] = mapped_column(Text, nullable=True)


class CSession(CBase):
    __tablename__: str = "Session"

    ID: Mapped[int] = _PrimaryKey()
    Account_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Accounts.ID"), nullable=True
    )
    Olympiad_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Olympiads.ID"), nullable=True
    )
    Start: Mapped[int] = mapped_column(Integer, nullable=True)
    End: Mapped[int] = mapped_column(Integer, nullable=True)


class CSubscriptions(CBase):
    __tablename__: str = "Subscriptions"

    ID: Mapped[int] = _PrimaryKey()
    Account_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Accounts.ID"), nullable=True
    )
    Olympiad_ID: Mapped[int] = mapped_column(
        Integer, ForeignKey("Olympiads.ID"), nullable=True
    )
