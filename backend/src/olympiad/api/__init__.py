from fastapi import APIRouter

from . import admin, auth, catalog, files, health, profile, quiz, results

Route: APIRouter = APIRouter(prefix="/api")
Route.include_router(auth.Router)
Route.include_router(admin.Router)
Route.include_router(profile.Router)
Route.include_router(quiz.Router)
Route.include_router(results.Router)
Route.include_router(catalog.Router)
Route.include_router(files.Router)
Route.include_router(health.Router)

__all__ = ["Route"]
