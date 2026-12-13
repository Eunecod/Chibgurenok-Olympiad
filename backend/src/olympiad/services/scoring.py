from collections.abc import Hashable
from typing import cast

from pydantic import JsonValue

type Reply = list[dict[str, JsonValue]]


def ScoreReply(QuizReply: Reply, UserReply: Reply) -> tuple[int, Reply]:
    """Проверяет ответы по id вопроса. Возвращает (сумма баллов, тело ответа для хранения)."""
    dictUser: dict[object, JsonValue] = {
        item.get("id"): item.get("answer") for item in UserReply
    }

    nTotal: int = 0
    listBody: Reply = []
    for question in QuizReply:
        nID: JsonValue = question.get("id")
        answer: JsonValue = dictUser.get(nID)

        nPoint: int = 0
        if _IsCorrect(question.get("correct"), answer):
            Score: JsonValue = question.get("score")
            if Score and isinstance(Score, (int, float, str)):
                nPoint = int(Score)

        nTotal += nPoint
        listBody.append(
            {"id": nID, "answer": answer if answer is not None else [], "point": nPoint}
        )

    return nTotal, listBody


def ZeroReply(UserReply: Reply) -> Reply:
    return [
        {
            "id": item.get("id"),
            "answer": item.get("answer") if item.get("answer") is not None else [],
            "point": 0,
        }
        for item in UserReply
    ]


def _IsCorrect(Correct: JsonValue, Answer: JsonValue) -> bool:
    if Answer is None or Answer == [] or Answer == "":
        return False

    try:
        if isinstance(Correct, list) and isinstance(Answer, list):
            return set(cast("list[Hashable]", Correct)) == set(
                cast("list[Hashable]", Answer)
            )
        if isinstance(Correct, list) and isinstance(Answer, str):
            return Answer in Correct
        if isinstance(Correct, str) and isinstance(Answer, str):
            return Correct == Answer
        if isinstance(Correct, int) and isinstance(Answer, int):
            return Correct == Answer
    except TypeError:
        return False

    return False
