import sys

from uvicorn import run

from .config import DEBUG, HOST, PORT


def main() -> None:
    """olympiad - запуск сервера; olympiad create-admin - создание администратора."""
    command = sys.argv[1] if len(sys.argv) > 1 else "serve"

    if command == "create-admin":
        from .cli import create_admin

        sys.exit(create_admin())
    if command == "serve":
        run("olympiad.app:app", host=HOST, port=PORT, reload=DEBUG)
        return

    print(
        f"Неизвестная команда: {command}\nДоступно: serve, create-admin",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
