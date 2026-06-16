import uuid
from typing import final, override

from sqlalchemy.exc import IntegrityError

from core.users import User, UserRepository
from services.api.common.exceptions import EmailAlreadyExistsError
from services.api.common.services import BaseService
from services.api.web.users.schemas import ProfileUpdate, UserUpdate


@final
class UpdateUserService(BaseService):
    @override
    async def execute(
        self,
        user_id: uuid.UUID,
        data: ProfileUpdate | UserUpdate,
    ) -> User | None:
        repository = UserRepository(self.session)
        payload = data.model_dump(exclude_unset=True)
        new_email = payload.get("email")
        if new_email is not None:
            owner = await repository.get_by_email(new_email)
            if owner is not None and owner.id != user_id:
                raise EmailAlreadyExistsError
        try:
            user = await repository.update(user_id, payload)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise EmailAlreadyExistsError from exc
        return user
