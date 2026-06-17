import uuid
from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_session
from core.tokens import TokenPayload
from services.api.common.dependencies import get_token_payload
from services.api.common.schemas import Page, PaginationParams, build_page
from services.api.web.accounts.schemas import AccountWithPayments
from services.api.web.accounts.services.get_list import ListAccountsService


async def list_my_accounts(
    payload: Annotated[TokenPayload, Depends(get_token_payload)],
    session: Annotated[AsyncSession, Depends(get_session)],
    pagination: Annotated[PaginationParams, Query()],
) -> Page[AccountWithPayments]:
    service = ListAccountsService(session)
    accounts, total = await service.execute(
        payload.sub,
        limit=pagination.limit,
        offset=pagination.offset,
    )
    items = [
        AccountWithPayments.model_validate(account) for account in accounts
    ]
    return build_page(items, total, pagination)


async def list_user_accounts(
    user_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    pagination: Annotated[PaginationParams, Query()],
) -> Page[AccountWithPayments]:
    service = ListAccountsService(session)
    accounts, total = await service.execute(
        user_id,
        limit=pagination.limit,
        offset=pagination.offset,
    )
    items = [
        AccountWithPayments.model_validate(account) for account in accounts
    ]
    return build_page(items, total, pagination)
