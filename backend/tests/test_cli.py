import sqlite3
import subprocess
import sys
import tempfile
from os import environ
from pathlib import Path


def _run(data_directory: Path, *args: str) -> subprocess.CompletedProcess:
    """CLI запускается отдельным процессом: у него собственная конфигурация и событийный цикл."""
    env = {
        **environ,
        "DATA_DIRECTORY": str(data_directory),
        "SECRET_KEY": "x" * 40,
        "PYTHONIOENCODING": "utf-8",
    }
    env.pop("DATABASE_URL", None)
    env.pop("STORAGE_DIRECTORY", None)
    code = (
        "import sys; from olympiad.cli import create_admin; "
        "sys.exit(create_admin('Админ', sys.argv[1], sys.argv[2]))"
    )
    return subprocess.run(
        [sys.executable, "-c", code, *args],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


def test_create_admin_command():
    data = Path(tempfile.mkdtemp(prefix="olympiad-cli-"))

    first = _run(data, "cli-admin", "long-enough-pass")
    assert first.returncode == 0, first.stderr

    with sqlite3.connect(data / "database" / "app.db") as db:
        row = db.execute("SELECT Login, Active FROM Admin").fetchone()
    assert row == ("cli-admin", "1")

    assert _run(data, "cli-admin", "long-enough-pass").returncode == 1  # логин занят
    assert _run(data, "other-admin", "short").returncode == 1  # слабый пароль
