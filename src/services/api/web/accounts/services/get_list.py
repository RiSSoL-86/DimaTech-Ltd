import uuid
from collections.abc import Sequence
from typing import final, override

from core.accounts import Account, AccountRepository
from services.api.common.services import BaseService


@final
class ListAccountsService(BaseService):
    """List the accounts that belong to a single user."""

    @override
    async def execute(
        self,
        user_id: uuid.UUID,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[Account], int]:
        repository = AccountRepository(self.session)
        accounts, total = await repository.list_by_user(
            user_id,
            limit=limit,
            offset=offset,
        )
        return accounts, total
