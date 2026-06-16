from fastapi import APIRouter, Depends, status

from services.api.common.dependencies import require_admin
from services.api.web.payments.handlers import (
    get_payment,
    list_account_payments,
    list_my_payments,
    process_webhook,
)

router = APIRouter(prefix="/payments", tags=["payments"])
router.add_api_route("/me", list_my_payments, methods=["GET"])
router.add_api_route(
    "/account/{account_id}",
    list_account_payments,
    methods=["GET"],
    dependencies=[Depends(require_admin)],
)
router.add_api_route("/{payment_id}", get_payment, methods=["GET"])
router.add_api_route(
    "/webhook",
    process_webhook,
    methods=["POST"],
    status_code=status.HTTP_200_OK,
)
