from typing import final, override

from core.tokens import TokenPair
from core.users import UserRepository
from services.api.common.security import password_helper
from services.api.common.services import BaseService
from services.api.web.auth.schemas import SignInRequest
from services.api.web.auth.utils import issue_token_pair


@final
class SignInService(BaseService):
    """Authenticate a user and issue an access/refresh token pair."""

    @override
    async def execute(self, data: SignInRequest) -> TokenPair | None:
        user_repository = UserRepository(self.session)
        user = await user_repository.get_by_email(data.email)
        if user is None or not user.is_active:
            return None
        verified, _updated_hash = password_helper.verify_and_update(
            data.password,
            user.hashed_password,
        )
        if not verified:
            return None
        token_pair = await issue_token_pair(self.session, user)
        await self.session.commit()
        return token_pair
