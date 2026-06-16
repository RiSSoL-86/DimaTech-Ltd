import uuid
from collections.abc import Sequence
from decimal import Decimal
from typing import final

from sqlalchemy import update
from sqlalchemy.orm import selectinload

from core.accounts.models import Account
from core.common import BaseRepository


@final
class AccountRepository(BaseRepository[Account, uuid.UUID]):
    """Data access for the Account entity."""

    model = Account

    async def list_by_user(
        self,
        user_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[Account], int]:
        """Accounts of a single user, with their payments eagerly loaded."""
        return await self._paginate(
            Account.user_id == user_id,
            options=(selectinload(Account.payments),),
            limit=limit,
            offset=offset,
        )

    async def credit(self, account_id: uuid.UUID, amount: Decimal) -> None:
        """Atomically add ``amount`` to the account balance."""
        stmt = (
            update(Account)
            .where(Account.id == account_id)
            .values(balance=Account.balance + amount)
        )
        await self.session.execute(stmt)
