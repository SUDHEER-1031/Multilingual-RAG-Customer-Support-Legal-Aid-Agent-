from fastapi import APIRouter

from app.api.v1 import (
    admin_documents,
    auth,
    chat,
    documents,
    health,
    history,
    legal,
    schemes,
    voice,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(admin_documents.router)
api_router.include_router(documents.router)
api_router.include_router(chat.router)
api_router.include_router(history.router)
api_router.include_router(schemes.router)
api_router.include_router(legal.router)
api_router.include_router(voice.router)
