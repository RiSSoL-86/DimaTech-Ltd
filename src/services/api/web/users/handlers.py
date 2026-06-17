import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_session
from core.tokens import TokenPayload
from services.api.common.dependencies import get_token_payload
from services.api.common.schemas import Page, PaginationParams, build_page
from services.api.web.users.schemas import (
    CreateUserRequest,
    ProfileUpdate,
    UserRead,
    UserUpdate,
    UserWithAccounts,
)
from services.api.web.users.services.create import CreateUserService
from services.api.web.users.services.delete import DeleteUserService
from services.api.web.users.services.get import GetUserService
from services.api.web.users.services.get_list import ListUsersService
from services.api.web.users.services.update import UpdateUserService


async def get_me(
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserWithAccounts:
    service = GetUserService(session)
    user = await service.execute(payload.sub)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return UserWithAccounts.model_validate(user)


async def update_me(
    data: ProfileUpdate,
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    service = UpdateUserService(session)
    user = await service.execute(payload.sub, data)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return UserRead.model_validate(user)


async def get_user(
    user_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserWithAccounts:
    service = GetUserService(session)
    user = await service.execute(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return UserWithAccounts.model_validate(user)


async def list_users(
    session: Annotated[AsyncSession, Depends(get_session)],
    pagination: Annotated[PaginationParams, Query()],
) -> Page[UserWithAccounts]:
    service = ListUsersService(session)
    users, total = await service.execute(
        limit=pagination.limit,
        offset=pagination.offset,
    )
    items = [UserWithAccounts.model_validate(user) for user in users]
    return build_page(items, total, pagination)


async def create_user(
    data: CreateUserRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    service = CreateUserService(session)
    user = await service.execute(data)
    return UserRead.model_validate(user)


async def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRead:
    service = UpdateUserService(session)
    user = await service.execute(user_id, data)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return UserRead.model_validate(user)


async def delete_user(
    user_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> None:
    service = DeleteUserService(session)
    deleted = await service.execute(user_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
