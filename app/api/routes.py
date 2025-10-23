from fastapi import APIRouter
from .v1 import receipts, analytics, chat

router = APIRouter()
router.include_router(receipts.router, prefix="/v1/receipts", tags=["receipts"])
router.include_router(analytics.router, prefix="/v1/analytics", tags=["analytics"])
router.include_router(chat.router, prefix="/v1/chat", tags=["chat"])
