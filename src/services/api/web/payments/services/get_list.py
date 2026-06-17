import uuid
from collections.abc import Sequence
from typing import final, override

from core.payments import Payment, PaymentRepository
from services.api.common.services import BaseService


@final
class ListPaymentsService(BaseService):
    """List the payments that belong to a single user."""

    @override
    async def execute(
        self,
        user_id: uuid.UUID,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[Payment], int]:
        repository = PaymentRepository(self.session)
        payments, total = await repository.list_by_user(
            user_id,
            limit=limit,
            offset=offset,
        )
        return payments, total
