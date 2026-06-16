import uuid
from typing import final, override

from core.payments import Payment, PaymentRepository
from services.api.common.services import BaseService


@final
class GetPaymentService(BaseService):
    """Fetch a single payment with its account (for ownership checks)."""

    @override
    async def execute(self, payment_id: uuid.UUID) -> Payment | None:
        repository = PaymentRepository(self.session)
        return await repository.get_with_account(payment_id)
