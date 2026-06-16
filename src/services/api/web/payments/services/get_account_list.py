import uuid
from collections.abc import Sequence
from typing import final, override

from core.payments import Payment, PaymentRepository
from services.api.common.services import BaseService


@final
class ListAccountPaymentsService(BaseService):
    """List the payments credited to a single account."""

    @override
    async def execute(
        self,
        account_id: uuid.UUID,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[Payment], int]:
        repository = PaymentRepository(self.session)
        payments, total = await repository.list_by_account(
            account_id,
            limit=limit,
            offset=offset,
        )
        return payments, total
