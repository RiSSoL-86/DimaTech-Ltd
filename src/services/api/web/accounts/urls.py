from fastapi import APIRouter, Depends

from services.api.common.dependencies import require_admin
from services.api.web.accounts.handlers import (
    list_my_accounts,
    list_user_accounts,
)

router = APIRouter(prefix="/accounts", tags=["accounts"])
router.add_api_route("/me", list_my_accounts, methods=["GET"])
router.add_api_route(
    "/{user_id}",
    list_user_accounts,
    methods=["GET"],
    dependencies=[Depends(require_admin)],
)
