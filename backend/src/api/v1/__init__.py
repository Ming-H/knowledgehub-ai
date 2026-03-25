"""
API v1 router configuration.
"""

from fastapi import APIRouter

from src.api.v1.auth import router as auth_router
from src.api.v1.chat import router as chat_router
from src.api.v1.documents import router as documents_router
from src.api.v1.knowledge_bases import router as knowledge_bases_router
from src.api.v1.search import router as search_router

api_router = APIRouter()

# Include all v1 routers
api_router.include_router(auth_router)
api_router.include_router(knowledge_bases_router)
api_router.include_router(documents_router)
api_router.include_router(search_router)
api_router.include_router(chat_router)
