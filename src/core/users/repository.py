import uuid
from collections.abc import Sequence
from typing import final

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.common import BaseRepository
from core.users.models import User


@final
class UserRepository(BaseRepository[User, uuid.UUID]):
    """Data access for the User entity."""

    model = User

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).filter_by(email=email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_accounts(self, pk: uuid.UUID) -> User | None:
        """Fetch a user with their accounts eagerly loaded."""
        stmt = (
            select(User).filter_by(id=pk).options(selectinload(User.accounts))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_with_accounts(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[User], int]:
        """Page users with their accounts eagerly loaded (no N+1)."""
        return await self._paginate(
            options=(selectinload(User.accounts),),
            limit=limit,
            offset=offset,
        )
