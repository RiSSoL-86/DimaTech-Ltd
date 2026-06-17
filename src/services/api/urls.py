from fastapi import APIRouter

from services.api.web.urls import router as mobile_router

router = APIRouter(prefix="/api")
router.include_router(mobile_router)
