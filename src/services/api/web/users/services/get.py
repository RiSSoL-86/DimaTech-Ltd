import uuid
from typing import final, override

from core.users import User, UserRepository
from services.api.common.services import BaseService


@final
class GetUserService(BaseService):
    @override
    async def execute(self, user_id: uuid.UUID) -> User | None:
        users_repository = UserRepository(self.session)
        return await users_repository.get_with_accounts(user_id)
