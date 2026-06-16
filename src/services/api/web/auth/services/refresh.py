from datetime import UTC, datetime
from typing import final, override

from core.tokens import RefreshTokenRepository, TokenPair, TokenRepository
from core.users import UserRepository
from services.api.common.services import BaseService
from services.api.web.auth.utils import issue_token_pair


@final
class RefreshService(BaseService):
    """Exchange a valid refresh token for a fresh pair, rotating it."""

    @override
    async def execute(self, refresh_token: str) -> TokenPair | None:
        token_repository = TokenRepository()
        token_hash = token_repository.hash_refresh_token(refresh_token)
        refresh_repository = RefreshTokenRepository(self.session)
        stored_token = await refresh_repository.get_by_hash(token_hash)
        if stored_token is None or stored_token.revoked:
            return None
        if stored_token.expires_at < datetime.now(UTC):
            return None
        user_repository = UserRepository(self.session)
        user = await user_repository.get(stored_token.user_id)
        if user is None or not user.is_active:
            return None
        await refresh_repository.update(stored_token.id, {"revoked": True})
        token_pair = await issue_token_pair(self.session, user)
        await self.session.commit()
        return token_pair
