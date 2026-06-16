from collections.abc import Sequence
from typing import final, override

from core.users import User, UserRepository
from services.api.common.services import BaseService


@final
class ListUsersService(BaseService):
    @override
    async def execute(
        self,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[User], int]:
        repository = UserRepository(self.session)
        users, total = await repository.list_with_accounts(
            limit=limit,
            offset=offset,
        )
        return users, total
