from typing import final, override

from core.tokens import RefreshTokenRepository, TokenRepository
from services.api.common.services import BaseService


@final
class LogoutService(BaseService):
    """Revoke a refresh token. Idempotent: unknown tokens are a no-op."""

    @override
    async def execute(self, refresh_token: str) -> None:
        token_repository = TokenRepository()
        token_hash = token_repository.hash_refresh_token(refresh_token)
        refresh_repository = RefreshTokenRepository(self.session)
        stored_token = await refresh_repository.get_by_hash(token_hash)
        if stored_token is None:
            return
        await refresh_repository.update(stored_token.id, {"revoked": True})
        await self.session.commit()
