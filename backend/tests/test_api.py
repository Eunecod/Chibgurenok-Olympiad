# pyright: reportAny=false
# Ответы `response.json()` в тестах динамические, поэтому reportAny здесь отключён.
from io import BytesIO

from conftest import Login
from fastapi.testclient import TestClient
from PIL import Image

QUESTIONS = [
    {
        "id": 0,
        "type": "single",
        "score": 40,
        "issue": "q0",
        "image": {"name": ""},
        "options": [{"id": 0, "text": "a"}, {"id": 1, "text": "b"}],
        "correct": 1,
    },
    {
        "id": 1,
        "type": "multiple",
        "score": 60,
        "issue": "q1",
        "image": {"name": ""},
        "options": [{"id": 0, "text": "a"}, {"id": 1, "text": "b"}],
        "correct": [0, 1],
    },
]


def test_health(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_public_endpoints_and_headers(client: TestClient) -> None:
    response = client.get("/api/get/disciplines")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert client.get("/api/result").json() == {"results": []}
    assert client.get("/docs").status_code == 404


def test_protected_requires_auth(client: TestClient) -> None:
    assert client.get("/api/protected").status_code == 401
    assert client.get("/api/profile").status_code == 401
    assert (
        client.post(
            "/api/admin/create/discipline", json={"subject": "x", "level": "1"}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/admin/upload/file", files={"File": ("a.txt", b"x")}
        ).status_code
        == 401
    )


def test_login_rate_limit_and_bad_token(client: TestClient) -> None:
    for _ in range(3):
        assert (
            client.post(
                "/api/login", data={"username": "nobody", "password": "x"}
            ).status_code
            == 401
        )
    assert (
        client.post(
            "/api/login", data={"username": "nobody", "password": "x"}
        ).status_code
        == 429
    )
    assert (
        client.get(
            "/api/protected", headers={"Authorization": "Bearer garbage"}
        ).status_code
        == 401
    )


def test_full_flow(client: TestClient, admin: dict[str, str], today: int) -> None:
    # Администратор создаёт дисциплину и олимпиаду.
    disciplines = client.post(
        "/api/admin/create/discipline",
        json={"subject": "Math", "level": "5"},
        headers=admin,
    ).json()["disciplines"]
    nDiscipline = disciplines[0]["id"]

    olympiad = {
        "title": "T",
        "describe": "d",
        "discipline": nDiscipline,
        "passage_time": 30,
        "access_date": today,
        "image": {"name": "p.png"},
        "document": {"name": ""},
    }
    assert (
        client.post(
            "/api/admin/create/olympiad",
            json={"olympiad": olympiad, "questions": QUESTIONS},
            headers=admin,
        ).status_code
        == 200
    )
    bad = dict(olympiad, image={"name": "../evil.png"})
    assert (
        client.post(
            "/api/admin/create/olympiad",
            json={"olympiad": bad, "questions": QUESTIONS},
            headers=admin,
        ).status_code
        == 422
    )

    # Публичная регистрация возвращает логин и пароль.
    signup = client.post(
        "/api/signup",
        json={
            "school": "S",
            "level": "5",
            "fullname": "Ivan",
            "subscribers": [{"id": nDiscipline}],
        },
    )
    credential = signup.json()["signup_csv"][0]
    user = Login(client, credential["Логин"], credential["Пароль"])

    # Обычный пользователь не получает доступ к админке.
    assert (
        client.post(
            "/api/admin/create/discipline",
            json={"subject": "x", "level": "1"},
            headers=user,
        ).status_code
        == 403
    )
    assert client.get("/api/admin/verification", headers=user).json() == {
        "session": False
    }
    assert client.get("/api/admin/verification", headers=admin).json() == {
        "session": True
    }

    profile = client.get("/api/profile", headers=user).json()
    assert profile["olympiads"][0]["active"] == 1
    nQuiz = profile["olympiads"][0]["quiz"]

    quiz = client.get(f"/api/quiz/{nQuiz}", headers=user).json()
    assert "correct" not in str(quiz["quiz"]) and 0 < quiz["timestamp"] <= 1800

    # Админ не может проходить тест как пользователь.
    assert client.get(f"/api/quiz/{nQuiz}", headers=admin).status_code == 403

    reply = {
        "reply_body": [{"id": 1, "answer": [1, 0]}, {"id": 0, "answer": 1}]
    }  # порядок не важен
    assert (
        client.post(f"/api/submit/quiz/{nQuiz}", json=reply, headers=user).status_code
        == 200
    )
    assert (
        client.post(f"/api/submit/quiz/{nQuiz}", json=reply, headers=user).status_code
        == 409
    )

    results = client.get("/api/result").json()["results"]
    assert results == [
        {
            "class": "5",
            "login": credential["Логин"],
            "subject": "Math",
            "level": "5",
            "assessed": 100,
        }
    ]

    admin_results = client.get(
        "/api/admin/result", params={"subject": "Math", "level": "6"}, headers=admin
    ).json()["results"]
    assert admin_results == []
    admin_results = client.get(
        "/api/admin/result", params={"subject": "Math"}, headers=admin
    ).json()["results"]
    assert len(admin_results) == 1

    nResult = admin_results[0]["id"]
    assert (
        client.get(f"/api/admin/get/reply/{nResult}", headers=admin).status_code == 200
    )
    update = {
        "assessed": 999,
        "reply_body": [
            {"id": 0, "answer": 1, "point": 10},
            {"id": 1, "answer": [0, 1], "point": 5},
        ],
    }
    assert (
        client.post(
            f"/api/admin/update/reply/{nResult}", json=update, headers=admin
        ).status_code
        == 200
    )
    assert client.get("/api/result").json()["results"][0]["assessed"] == 15


def test_admin_management_and_password_policy(
    client: TestClient, admin: dict[str, str]
) -> None:
    assert (
        client.post(
            "/api/admin/create/administrator",
            json={"fullname": "N", "login": "short-pw", "password": "123"},
            headers=admin,
        ).status_code
        == 422
    )
    body = {"fullname": "N", "login": "second-admin", "password": "long-enough-pass"}
    assert (
        client.post(
            "/api/admin/create/administrator", json=body, headers=admin
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/admin/create/administrator", json=body, headers=admin
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/login",
            data={"username": "second-admin", "password": "long-enough-pass"},
        ).json()["grand"]
        is True
    )
    client.cookies.clear()


def _png() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (4, 4), "red").save(buffer, "PNG")
    return buffer.getvalue()


def test_upload_and_download_safety(client: TestClient, admin: dict[str, str]) -> None:
    assert (
        client.post(
            "/api/admin/upload/file",
            files=[("File", ("pic.png", _png(), "image/png"))],
            headers=admin,
        ).status_code
        == 200
    )
    assert client.get("/storage/upload/pic.png").status_code == 200
    assert client.get("/api/download/file/pic.png").status_code == 200

    # Повтор, подделанное содержимое, опасные типы и имена отклоняются.
    assert (
        client.post(
            "/api/admin/upload/file",
            files=[("File", ("pic.png", _png(), "image/png"))],
            headers=admin,
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/admin/upload/file",
            files=[("File", ("fake.png", b"not an image", "image/png"))],
            headers=admin,
        ).status_code
        == 400
    )
    assert client.get("/storage/upload/fake.png").status_code == 404
    assert (
        client.post(
            "/api/admin/upload/file",
            files=[("File", ("x.html", b"<script>", "text/html"))],
            headers=admin,
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/admin/upload/file",
            files=[("File", ("..%2Fx.png", _png(), "image/png"))],
            headers=admin,
        ).status_code
        == 400
    )

    assert (
        client.get("/api/download/file/..%5C..%5Cdatabase%5Ctest.db").status_code == 404
    )
    template = client.get("/api/download/file/csv-student")
    assert template.status_code == 200
    assert "Школа" in template.content.decode("utf-8")
    assert client.get("/storage/download/template.csv").status_code == 404
