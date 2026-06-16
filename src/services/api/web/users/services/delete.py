import uuid
from typing import final, override

from core.users import UserRepository
from services.api.common.services import BaseService


@final
class DeleteUserService(BaseService):
    """Delete a user. Returns False if no such user exists."""

    @override
    async def execute(self, user_id: uuid.UUID) -> bool:
        repository = UserRepository(self.session)
        user = await repository.get(user_id)
        if user is None:
            return False
        await self.session.delete(user)
        await self.session.commit()
        return True
