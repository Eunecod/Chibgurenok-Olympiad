"""Таблицы БД. Имена таблиц и колонок сохранены для совместимости с существующей базой."""

from sqlalchemy import Column, ForeignKey, Integer, Text

from .session import CBase


def _PrimaryKey() -> Column:
    return Column(
        Integer, nullable=True, unique=True, primary_key=True, autoincrement=True
    )


class CAccounts(CBase):
    __tablename__ = "Accounts"

    ID = _PrimaryKey()
    School = Column(Text, nullable=True)
    Class = Column(Text, nullable=True)
    Fullname = Column(Text, nullable=True)
    Login = Column(Text, nullable=True)
    Passhash = Column(Text, nullable=True)


class CAdmin(CBase):
    __tablename__ = "Admin"

    ID = _PrimaryKey()
    Fullname = Column(Text, nullable=True)
    Login = Column(Text, nullable=True)
    Passhash = Column(Text, nullable=True)
    # Устарело: подпись заменена ролью в JWT, колонка оставлена ради совместимости схемы.
    Key = Column(Text, nullable=True)
    Active = Column(Text, nullable=True, default=1)

    def IsActive(self) -> bool:
        return str(self.Active).strip().lower() in ("1", "true")


class CDisciplines(CBase):
    __tablename__ = "Disciplines"

    ID = _PrimaryKey()
    Subject = Column(Text, nullable=True)
    Level = Column(Text, nullable=True)


class CMailbox(CBase):
    __tablename__ = "Mailbox"

    ID = _PrimaryKey()
    Name = Column(Text, nullable=True)
    Email = Column(Text, nullable=True)
    Message = Column(Text, nullable=True)
    IsRead = Column(Integer, nullable=True, default=0)


class CQuizzes(CBase):
    __tablename__ = "Quizzes"

    ID = _PrimaryKey()
    Quiz_Body = Column(Text, nullable=True)
    Quiz_Reply = Column(Text, nullable=True)


class COlympiads(CBase):
    __tablename__ = "Olympiads"

    ID = _PrimaryKey()
    Discipline = Column(Integer, ForeignKey("Disciplines.ID"), nullable=True)
    Passage_Time = Column(Integer, nullable=True)
    Access_Date = Column(Integer, nullable=True)
    Quiz = Column(Integer, ForeignKey("Quizzes.ID"), nullable=True)
    Title = Column(Text, nullable=True)
    Describe = Column(Text, nullable=True)
    Path_Preview = Column(Text, nullable=True)
    Document = Column(Text, nullable=True)


class CResults(CBase):
    __tablename__ = "Results"

    ID = _PrimaryKey()
    Account_ID = Column(Integer, ForeignKey("Accounts.ID"), nullable=True)
    Olympiad_ID = Column(Integer, ForeignKey("Olympiads.ID"), nullable=True)
    Assessed = Column(Integer, nullable=True)
    Reply_Body = Column(Text, nullable=True)


class CSession(CBase):
    __tablename__ = "Session"

    ID = _PrimaryKey()
    Account_ID = Column(Integer, ForeignKey("Accounts.ID"), nullable=True)
    Olympiad_ID = Column(Integer, ForeignKey("Olympiads.ID"), nullable=True)
    Start = Column(Integer, nullable=True)
    End = Column(Integer, nullable=True)


class CSubscriptions(CBase):
    __tablename__ = "Subscriptions"

    ID = _PrimaryKey()
    Account_ID = Column(Integer, ForeignKey("Accounts.ID"), nullable=True)
    Olympiad_ID = Column(Integer, ForeignKey("Olympiads.ID"), nullable=True)
