from typing import final, override

from sqlalchemy.exc import IntegrityError

from core.users import User, UserRepository
from services.api.common.exceptions import EmailAlreadyExistsError
from services.api.common.security import password_helper
from services.api.common.services import BaseService
from services.api.web.users.schemas import CreateUserRequest


@final
class CreateUserService(BaseService):
    """Create a user; raises EmailAlreadyExistsError on a taken email."""

    @override
    async def execute(self, data: CreateUserRequest) -> User:
        repository = UserRepository(self.session)
        existing_user = await repository.get_by_email(data.email)
        if existing_user is not None:
            raise EmailAlreadyExistsError
        hashed_password = password_helper.hash(data.password)
        payload = {
            "email": data.email,
            "hashed_password": hashed_password,
            "first_name": data.first_name,
            "last_name": data.last_name,
            "role": data.role,
            "is_superuser": False,
        }
        try:
            user = await repository.create(payload)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise EmailAlreadyExistsError from exc
        return user
