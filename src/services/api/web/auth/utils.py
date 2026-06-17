from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app_settings import settings
from core.tokens import RefreshTokenRepository, TokenPair, TokenRepository
from core.users import User


async def issue_token_pair(session: AsyncSession, user: User) -> TokenPair:
    """Mint an access token and a fresh refresh token for the user.

    The refresh token is persisted as a hash; the raw value is returned
    to the caller and never stored. Does not commit — the caller does.
    """
    token_repository = TokenRepository()
    access_token = token_repository.create_access_token(user)
    refresh_token = token_repository.generate_refresh_token()
    token_hash = token_repository.hash_refresh_token(refresh_token)
    expires_at = datetime.now(UTC) + timedelta(
        days=settings.jwt.refresh_token_expire_days,
    )
    refresh_repository = RefreshTokenRepository(session)
    await refresh_repository.create(
        {
            "user_id": user.id,
            "token_hash": token_hash,
            "expires_at": expires_at,
        }
    )
    return TokenPair(access_token=access_token, refresh_token=refresh_token)
