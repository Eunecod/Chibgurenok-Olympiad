import sqlite3
import tempfile
from os import environ
from pathlib import Path

# Окружение должно быть задано до импорта приложения.
_TMP = Path(tempfile.mkdtemp(prefix="olympiad-tests-"))

environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{(_TMP / 'test.db').as_posix()}"
environ["STORAGE_DIRECTORY"] = str(_TMP / "storage")
environ["SECRET_KEY"] = "test-secret-key-0123456789abcdef0123456789abcdef"
environ["LOGIN_MAX_ATTEMPTS"] = "3"

import pytest
from fastapi.testclient import TestClient

from olympiad.app import app
from olympiad.core.clock import CurrentDatestamp
from olympiad.core.security import CreatePasshash

ADMIN_LOGIN, ADMIN_PASSWORD = "root-admin", "correct-horse-battery"


@pytest.fixture(scope="session")
def today() -> int:
    return CurrentDatestamp()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as _client:
        with sqlite3.connect(_TMP / "test.db") as db:
            _ = db.execute(
                "INSERT INTO Admin (Fullname, Login, Passhash, Active) VALUES (?, ?, ?, '1')",
                ("Root Admin", ADMIN_LOGIN, CreatePasshash(ADMIN_PASSWORD)),
            )
        yield _client


def Login(client: TestClient, sLogin: str, sPassword: str) -> dict[str, str]:
    """Возвращает заголовок Authorization; cookie клиента очищаются, чтобы роли не смешивались."""
    response = client.post(
        "/api/login", data={"username": sLogin, "password": sPassword}
    )
    assert response.status_code == 200, response.text
    client.cookies.clear()
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.fixture(scope="session")
def admin(client: TestClient) -> dict[str, str]:
    return Login(client, ADMIN_LOGIN, ADMIN_PASSWORD)
