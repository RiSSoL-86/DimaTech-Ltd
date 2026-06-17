import hmac
from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    APIKeyHeader,
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from app_settings import settings
from core.tokens import TokenPayload, TokenRepository
from core.users import Role

bearer_scheme = HTTPBearer(auto_error=False)
admin_api_key_scheme = APIKeyHeader(name="API-KEY", auto_error=False)


async def verify_admin_api_key(
    api_key: Annotated[str | None, Depends(admin_api_key_scheme)],
) -> None:
    """Gate the admin-creation endpoint behind a shared API key."""
    expected = settings.security.admin_api_key
    if api_key is None or not hmac.compare_digest(api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key.",
        )


async def get_token_payload(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> TokenPayload:
    """Extract and validate the bearer access token from the request."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token_repository = TokenRepository()
    payload = token_repository.decode_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def require_roles(
    *roles: Role,
) -> Callable[[TokenPayload], Coroutine[Any, Any, TokenPayload]]:
    """Role-based access guard.

    Allows users with one of the requested roles or any superuser.
    Reads the role straight from the token; raises 403 otherwise.
    """

    async def guard(
        payload: Annotated[TokenPayload, Depends(get_token_payload)],
    ) -> TokenPayload:
        if payload.is_superuser or payload.role in roles:
            return payload
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions.",
        )

    return guard


async def require_superuser(
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
) -> TokenPayload:
    """Allow only superusers; raises 403 otherwise."""
    if payload.is_superuser:
        return payload
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Superuser privileges required.",
    )


require_admin = require_roles(Role.ADMIN)
