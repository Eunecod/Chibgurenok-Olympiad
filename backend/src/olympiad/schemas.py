"""Pydantic-схемы входящих запросов. Имена полей совпадают с тем, что отправляет фронтенд."""

from typing import Annotated, ClassVar, cast

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    JsonValue,
    model_validator,
)

from .config import MAX_SIGNUP_ROWS


def _Clean(value: object) -> object:
    if value is None:
        return ""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, str):
        return value.strip()
    return value


Text = Annotated[str, BeforeValidator(_Clean), Field(max_length=200)]
LongText = Annotated[str, BeforeValidator(_Clean), Field(max_length=5000)]

# Допустимое имя файла: без путей и спецсимволов. Пустое имя = файл не задан.
FileName = Annotated[
    str,
    BeforeValidator(_Clean),
    Field(max_length=128, pattern=r"^([A-Za-z0-9][A-Za-z0-9._-]*)?$"),
]


class _Schema(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="ignore")


# --- Регистрация ---------------------------------------------------------


class SubscriberIn(_Schema):
    id: int


class SignupIn(_Schema):
    school: Text = Field(min_length=1)
    level: Text = Field(min_length=1)
    fullname: Text = Field(min_length=1)
    subscribers: list[SubscriberIn] = Field(max_length=100)


class SignupRow(_Schema):
    school: Text = Field(alias="Школа", min_length=1)
    level: Text = Field(alias="Класс", min_length=1)
    fullname: Text = Field(alias="ФИО", min_length=1)

    model_config: ClassVar[ConfigDict] = ConfigDict(
        extra="ignore", populate_by_name=True
    )


class SignupCsvIn(_Schema):
    CSV: list[SignupRow] = Field(min_length=1, max_length=MAX_SIGNUP_ROWS)
    subscribers: list[SubscriberIn] = Field(max_length=100)

    @model_validator(mode="before")
    @classmethod
    def _DropBlankRows(cls, data: object) -> object:
        if not isinstance(data, dict):
            return data

        Payload = cast("dict[str, object]", data)
        Rows = Payload.get("CSV")
        if isinstance(Rows, list):
            Payload["CSV"] = [
                row
                for row in cast("list[object]", Rows)
                if not (
                    isinstance(row, dict)
                    and not any(
                        str(v).strip()
                        for v in cast("dict[str, object]", row).values()
                        if v is not None
                    )
                )
            ]
        return Payload


# --- Администрирование ----------------------------------------------------


class DisciplineIn(_Schema):
    subject: Text = Field(min_length=1)
    level: Text = Field(min_length=1)


class AdministratorIn(_Schema):
    fullname: Text = Field(min_length=1)
    login: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=8, max_length=72)


class FileRef(_Schema):
    name: FileName = ""


class OptionIn(_Schema):
    id: int
    text: Annotated[str, BeforeValidator(_Clean), Field(max_length=1000)] = ""


class QuestionIn(_Schema):
    id: int
    type: Text = Field(min_length=1)
    score: int = Field(ge=0, le=100)
    issue: LongText = ""
    image: FileRef = Field(default_factory=FileRef)
    options: list[OptionIn] = Field(default_factory=list, max_length=100)
    correct: JsonValue = None


class OlympiadIn(_Schema):
    title: Text = Field(min_length=1)
    describe: LongText = ""
    discipline: int
    passage_time: int = Field(ge=1, le=1440)
    access_date: int = Field(ge=19000101, le=99991231)
    image: FileRef = Field(default_factory=FileRef)
    document: FileRef = Field(default_factory=FileRef)


class OlympiadCreateIn(_Schema):
    olympiad: OlympiadIn
    questions: list[QuestionIn] = Field(max_length=500)


class ReplyItem(_Schema):
    id: int
    answer: JsonValue = None
    point: int | None = 0


class ReplyUpdateIn(_Schema):
    assessed: int | None = None
    reply_body: list[ReplyItem] = Field(max_length=500)


# --- Прохождение теста ----------------------------------------------------


class SubmitItem(_Schema):
    id: int
    answer: JsonValue = None


class SubmitIn(_Schema):
    reply_body: list[SubmitItem] = Field(max_length=500)
