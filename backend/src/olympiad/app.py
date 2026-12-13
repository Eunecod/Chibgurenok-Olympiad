from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from .api import Route
from .config import CORS_ORIGINS, DEBUG, UPLOAD_DIRECTORY
from .db import Engine, InitDatabase

UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def Lifespan(_app: FastAPI):
    await InitDatabase()
    yield
    await Engine.dispose()


app: FastAPI = FastAPI(
    lifespan=Lifespan,
    docs_url="/docs" if DEBUG else None,
    redoc_url=None,
    openapi_url="/openapi.json" if DEBUG else None,
)
app.include_router(Route)
# Раздаётся только каталог загрузок: шаблоны и прочие служебные файлы остаются закрытыми.
app.mount(
    "/storage/upload", StaticFiles(directory=str(UPLOAD_DIRECTORY)), name="storage"
)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.middleware("http")
async def SecurityHeaders(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response: Response = await call_next(request)
    _ = response.headers.setdefault("X-Content-Type-Options", "nosniff")
    _ = response.headers.setdefault("X-Frame-Options", "DENY")
    _ = response.headers.setdefault("Referrer-Policy", "same-origin")
    return response
