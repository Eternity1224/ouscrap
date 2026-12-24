from fastapi import APIRouter
from app.api.v1 import (
    dashboard, documents, collections, keywords,
    categories, settings, favorites, archives, exports, auth, sources,
)

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
router.include_router(documents.router, prefix="/documents", tags=["documents"])
router.include_router(collections.router, prefix="/collections", tags=["collections"])
router.include_router(keywords.router, prefix="/keywords", tags=["keywords"])
router.include_router(categories.router, prefix="/categories", tags=["categories"])
router.include_router(settings.router, prefix="/settings", tags=["settings"])
router.include_router(favorites.router, prefix="/favorites", tags=["favorites"])
router.include_router(archives.router, prefix="/archives", tags=["archives"])
router.include_router(exports.router, prefix="/exports", tags=["exports"])
router.include_router(sources.router, prefix="/sources", tags=["sources"])
