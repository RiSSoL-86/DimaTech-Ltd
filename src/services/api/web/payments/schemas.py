import uuid
from decimal import Decimal

from pydantic import Field

from services.api.common.schemas import CamelCaseModel


class PaymentRead(CamelCaseModel):
    id: uuid.UUID
    transaction_id: uuid.UUID
    account_id: uuid.UUID
    amount: Decimal


class WebhookRequest(CamelCaseModel):
    """Payload posted by the external payment system."""

    transaction_id: uuid.UUID
    account_id: uuid.UUID
    user_id: uuid.UUID
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=2)
    signature: str
