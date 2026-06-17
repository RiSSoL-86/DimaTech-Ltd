import uuid
from collections.abc import Sequence
from typing import final

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from core.accounts.models import Account
from core.common import BaseRepository
from core.payments.models import Payment


@final
class PaymentRepository(BaseRepository[Payment, uuid.UUID]):
    """Data access for the Payment entity."""

    model = Payment

    async def get_by_transaction_id(
        self,
        transaction_id: uuid.UUID,
    ) -> Payment | None:
        stmt = select(Payment).filter_by(transaction_id=transaction_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_account(self, pk: uuid.UUID) -> Payment | None:
        """Fetch a payment with its account loaded (for ownership checks)."""
        stmt = (
            select(Payment)
            .filter_by(id=pk)
            .options(selectinload(Payment.account))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_account(
        self,
        account_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[Payment], int]:
        """Payments credited to a single account."""
        return await self._paginate(
            Payment.account_id == account_id,
            limit=limit,
            offset=offset,
        )

    async def list_by_user(
        self,
        user_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[Payment], int]:
        """Payments for a single user, joined through their accounts."""
        stmt = (
            select(Payment)
            .join(Account, Payment.account_id == Account.id)
            .where(Account.user_id == user_id)
            .order_by(Payment.created_at, Payment.id)
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        payments = result.scalars().all()

        count_stmt = (
            select(func.count())
            .select_from(Payment)
            .join(Account, Payment.account_id == Account.id)
            .where(Account.user_id == user_id)
        )
        total = await self.session.scalar(count_stmt) or 0

        return payments, total
