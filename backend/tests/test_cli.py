import sqlite3
import subprocess
import sys
import tempfile
from os import environ
from pathlib import Path
from typing import cast


def _run(data_directory: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """CLI запускается отдельным процессом: у него собственная конфигурация и событийный цикл."""
    env = {
        **environ,
        "DATA_DIRECTORY": str(data_directory),
        "SECRET_KEY": "x" * 40,
        "PYTHONIOENCODING": "utf-8",
    }
    _ = env.pop("DATABASE_URL", None)
    _ = env.pop("STORAGE_DIRECTORY", None)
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
        check=False,
    )


def test_create_admin_command() -> None:
    data = Path(tempfile.mkdtemp(prefix="olympiad-cli-"))

    first = _run(data, "cli-admin", "long-enough-pass")
    assert first.returncode == 0, first.stderr

    with sqlite3.connect(data / "database" / "app.db") as db:
        row = cast(
            "tuple[str, str] | None",
            db.execute("SELECT Login, Active FROM Admin").fetchone(),
        )
    assert row == ("cli-admin", "1")

    assert _run(data, "cli-admin", "long-enough-pass").returncode == 1  # логин занят
    assert _run(data, "other-admin", "short").returncode == 1  # слабый пароль
