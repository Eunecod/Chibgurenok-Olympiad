from fastapi import APIRouter

from . import admin, auth, catalog, files, health, profile, quiz, results

Route: APIRouter = APIRouter(prefix="/api")
for _module in (auth, admin, profile, quiz, results, catalog, files, health):
    Route.include_router(_module.Router)

__all__ = ["Route"]
