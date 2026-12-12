from typing import Any


def ScoreReply(QuizReply: list, UserReply: list) -> tuple[int, list]:
    """Проверяет ответы по id вопроса. Возвращает (сумма баллов, тело ответа для хранения)."""
    dictUser: dict = {item.get("id"): item.get("answer") for item in UserReply}

    nTotal: int = 0
    listBody: list = []
    for question in QuizReply:
        nID: Any = question.get("id")
        answer: Any = dictUser.get(nID)

        nPoint: int = 0
        if _IsCorrect(question.get("correct"), answer):
            nPoint = int(question.get("score") or 0)

        nTotal += nPoint
        listBody.append(
            {"id": nID, "answer": answer if answer is not None else [], "point": nPoint}
        )

    return nTotal, listBody


def ZeroReply(UserReply: list) -> list:
    return [
        {
            "id": item.get("id"),
            "answer": item.get("answer") if item.get("answer") is not None else [],
            "point": 0,
        }
        for item in UserReply
    ]


def _IsCorrect(Correct: Any, Answer: Any) -> bool:
    if Answer is None or Answer == [] or Answer == "":
        return False

    try:
        if isinstance(Correct, list) and isinstance(Answer, list):
            return set(Correct) == set(Answer)
        if isinstance(Correct, list) and isinstance(Answer, str):
            return Answer in Correct
        if isinstance(Correct, str) and isinstance(Answer, str):
            return Correct == Answer
        if isinstance(Correct, int) and isinstance(Answer, int):
            return Correct == Answer
    except TypeError:
        return False

    return False
