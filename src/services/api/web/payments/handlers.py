import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_session
from core.payments import verify_signature
from core.tokens import TokenPayload
from core.users import Role
from services.api.common.dependencies import get_token_payload
from services.api.common.schemas import Page, PaginationParams, build_page
from services.api.web.payments.schemas import PaymentRead, WebhookRequest
from services.api.web.payments.services.get import GetPaymentService
from services.api.web.payments.services.get_account_list import (
    ListAccountPaymentsService,
)
from services.api.web.payments.services.get_list import ListPaymentsService
from services.api.web.payments.services.webhook import ProcessWebhookService


async def list_my_payments(
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
    session: Annotated[AsyncSession, Depends(get_session)],
    pagination: Annotated[PaginationParams, Query()],
) -> Page[PaymentRead]:
    service = ListPaymentsService(session)
    payments, total = await service.execute(
        payload.sub,
        limit=pagination.limit,
        offset=pagination.offset,
    )
    items = [PaymentRead.model_validate(payment) for payment in payments]
    return build_page(items, total, pagination)


async def list_account_payments(
    account_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    pagination: Annotated[PaginationParams, Query()],
) -> Page[PaymentRead]:
    service = ListAccountPaymentsService(session)
    payments, total = await service.execute(
        account_id,
        limit=pagination.limit,
        offset=pagination.offset,
    )
    items = [PaymentRead.model_validate(payment) for payment in payments]
    return build_page(items, total, pagination)


async def get_payment(
    payment_id: uuid.UUID,
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PaymentRead:
    service = GetPaymentService(session)
    payment = await service.execute(payment_id)
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    is_privileged = payload.is_superuser or payload.role == Role.ADMIN
    is_owner = payment.account.user_id == payload.sub
    if not (is_privileged or is_owner):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions.",
        )
    return PaymentRead.model_validate(payment)


async def process_webhook(
    data: WebhookRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PaymentRead:
    signature_valid = verify_signature(
        account_id=data.account_id,
        amount=data.amount,
        transaction_id=data.transaction_id,
        user_id=data.user_id,
        signature=data.signature,
    )
    if not signature_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid signature.",
        )
    service = ProcessWebhookService(session)
    payment = await service.execute(data)
    if payment is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unknown user or account ownership mismatch.",
        )
    return PaymentRead.model_validate(payment)
