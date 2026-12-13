"""Административные команды: olympiad create-admin."""

import asyncio
import sys
from getpass import getpass

from .db import Engine, InitDatabase, SessionFactory
from .schemas import AdministratorIn
from .services.administrators import CreateAdministrator, LoginTakenError


async def _create_admin(sFullname: str, sLogin: str, sPassword: str) -> None:
    await InitDatabase()
    try:
        async with SessionFactory() as db:
            await CreateAdministrator(db, sFullname, sLogin, sPassword)
    finally:
        await Engine.dispose()


def create_admin(sFullname: str = "", sLogin: str = "", sPassword: str = "") -> int:
    """Создаёт администратора. Недостающие значения запрашиваются в терминале."""
    sFullname = sFullname or input("ФИО: ").strip()
    sLogin = sLogin or input("Логин (от 3 символов): ").strip()
    sPassword = sPassword or getpass("Пароль (от 8 символов): ")

    try:
        # Те же правила, что и у API: длина логина и пароля, непустое ФИО.
        _ = AdministratorIn(fullname=sFullname, login=sLogin, password=sPassword)
    except ValueError as error:
        print(f"Некорректные данные: {error}", file=sys.stderr)
        return 1

    try:
        asyncio.run(_create_admin(sFullname, sLogin, sPassword))
    except LoginTakenError:
        print("Этот логин уже занят.", file=sys.stderr)
        return 1

    print(f"Администратор «{sLogin}» создан.")
    return 0
