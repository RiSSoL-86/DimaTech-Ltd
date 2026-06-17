from fastapi import APIRouter

from services.api.web.accounts.urls import router as accounts_router
from services.api.web.auth.urls import router as auth_router
from services.api.web.payments.urls import router as payments_router
from services.api.web.users.urls import router as users_router

router = APIRouter(prefix="/web")
router.include_router(auth_router)
router.include_router(accounts_router)
router.include_router(payments_router)
router.include_router(users_router)
