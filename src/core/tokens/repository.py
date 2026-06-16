import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import final

import jwt
from pydantic import ValidationError
from sqlalchemy import select

from app_settings import settings
from core.common import BaseRepository
from core.tokens.models import RefreshToken
from core.tokens.schemas import TokenPayload
from core.users import User


@final
class TokenRepository:
    """Issue and read stateless tokens."""

    @staticmethod
    def create_access_token(user: User) -> str:
        """Encode the user's public data and role into a signed JWT.

        Holds only non-sensitive claims (no password hash), so guards
        can read the role from the token without hitting the database.
        """
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(
            minutes=settings.jwt.access_token_expire_minutes,
        )
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
            "is_active": user.is_active,
            "is_superuser": user.is_superuser,
            "iat": issued_at,
            "exp": expires_at,
        }
        return jwt.encode(
            payload,
            settings.jwt.secret_key,
            algorithm=settings.jwt.algorithm,
        )

    @staticmethod
    def decode_access_token(token: str) -> TokenPayload | None:
        """Verify the signature and expiry, then return the claims.

        Returns None on any invalid, tampered, or expired token.
        """
        try:
            claims = jwt.decode(
                token,
                settings.jwt.secret_key,
                algorithms=[settings.jwt.algorithm],
            )
        except jwt.InvalidTokenError:
            return None
        try:
            return TokenPayload.model_validate(claims)
        except ValidationError:
            return None

    @staticmethod
    def generate_refresh_token() -> str:
        """Mint a new opaque refresh token (URL-safe random string)."""
        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_refresh_token(token: str) -> str:
        """Hash a refresh token for storage and lookup.

        The raw value is never persisted; only this digest is.
        """
        return hashlib.sha256(token.encode()).hexdigest()


@final
class RefreshTokenRepository(BaseRepository[RefreshToken, uuid.UUID]):
    """Data access for the RefreshToken entity."""

    model = RefreshToken

    async def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).filter_by(token_hash=token_hash)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
