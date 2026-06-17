import uuid
from decimal import Decimal

from pydantic import Field

from services.api.common.schemas import CamelCaseModel
from services.api.web.payments.schemas import PaymentRead


class AccountRead(CamelCaseModel):
    id: uuid.UUID
    balance: Decimal


class AccountWithPayments(AccountRead):
    """Account enriched with the payments credited to it."""

    payments: list[PaymentRead] = Field(default_factory=list)
