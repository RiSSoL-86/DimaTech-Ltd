from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_session
from core.users import Role
from services.api.web.auth.schemas import (
    RefreshTokenRequest,
    SignInRequest,
    SignUpRequest,
    TokenResponse,
)
from services.api.web.auth.services.logout import LogoutService
from services.api.web.auth.services.refresh import RefreshService
from services.api.web.auth.services.signin import SignInService
from services.api.web.users.schemas import CreateUserRequest, UserRead
from services.api.web.users.services.create import CreateUserService


async def user_signup(
    data: SignUpRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    service = CreateUserService(session)
    user = await service.execute(
        CreateUserRequest(email=data.email, password=data.password)
    )
    return UserRead.model_validate(user)


async def admin_signup(
    data: SignUpRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    service = CreateUserService(session)
    user = await service.execute(
        CreateUserRequest(
            email=data.email,
            password=data.password,
            role=Role.ADMIN,
        )
    )
    return UserRead.model_validate(user)


async def signin(
    data: SignInRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TokenResponse:
    service = SignInService(session)
    token_pair = await service.execute(data)
    if token_pair is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return TokenResponse(
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token,
    )


async def refresh(
    data: RefreshTokenRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TokenResponse:
    service = RefreshService(session)
    token_pair = await service.execute(data.refresh_token)
    if token_pair is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )
    return TokenResponse(
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token,
    )


async def logout(
    data: RefreshTokenRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    service = LogoutService(session)
    await service.execute(data.refresh_token)
