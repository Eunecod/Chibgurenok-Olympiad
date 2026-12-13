import re
from asyncio import to_thread
from io import BytesIO
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError

from ..config import (
    DOCUMENT_EXTENSIONS,
    IMAGE_EXTENSIONS,
    MAX_UPLOAD_BYTES,
    TEMPLATE_CSV,
    UPLOAD_DIRECTORY,
)
from .deps import RequireAdmin

Router: APIRouter = APIRouter()

_SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


def _Store(sName: str, Content: bytes) -> None:
    Target: Path = UPLOAD_DIRECTORY / sName
    if Path(sName).suffix.lower() in IMAGE_EXTENSIONS:
        # Повторное сохранение через Pillow проверяет, что это действительно изображение, и сжимает его.
        with Image.open(BytesIO(Content)) as img:
            img.load()  # pyright: ignore[reportUnknownMemberType, reportUnusedCallResult]
            if Target.suffix.lower() in (".jpg", ".jpeg") and img.mode not in (
                "RGB",
                "L",
            ):
                img = img.convert("RGB")
            img.save(Target, optimize=True, quality=80)
    else:
        _ = Target.write_bytes(Content)


@Router.post("/admin/upload/file", dependencies=[Depends(RequireAdmin)])
async def UploadFile_Olympiad_Endpoint(
    Files: Annotated[list[UploadFile], File(alias="File")],
) -> dict[str, object]:
    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)

    listStore: list[tuple[str, bytes]] = []
    for blob in Files:
        sName: str = blob.filename or ""
        if (
            not _SAFE_NAME.match(sName)
            or Path(sName).suffix.lower() not in IMAGE_EXTENSIONS | DOCUMENT_EXTENSIONS
        ):
            raise HTTPException(status_code=400, detail="Unsupported file name or type")
        if (UPLOAD_DIRECTORY / sName).exists():
            raise HTTPException(status_code=409, detail="File already exists")

        Content: bytes = await blob.read(MAX_UPLOAD_BYTES + 1)
        if len(Content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="File too large")
        listStore.append((sName, Content))

    for sName, Content in listStore:
        try:
            await to_thread(_Store, sName, Content)
        except (UnidentifiedImageError, OSError, ValueError):
            (UPLOAD_DIRECTORY / sName).unlink(missing_ok=True)
            raise HTTPException(
                status_code=400, detail=f"Invalid file: {sName}"
            ) from None

    return {}


@Router.get("/download/file/csv-student")
async def Download_Template_file() -> FileResponse:
    if not TEMPLATE_CSV.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(path=TEMPLATE_CSV, filename=TEMPLATE_CSV.name)


@Router.get("/download/file/{Filename}")
async def Download_file(Filename: str) -> FileResponse:
    Target: Path = (UPLOAD_DIRECTORY / Filename).resolve()
    if Target.parent != UPLOAD_DIRECTORY.resolve() or not Target.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(path=Target, filename=Target.name)
