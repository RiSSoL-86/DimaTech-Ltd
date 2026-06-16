import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app_settings import settings
from core.accounts import Account
from core.common import BaseModel
from core.database import get_session
from core.payments import Payment
from core.tokens import TokenRepository
from core.users import Role, User
from main import app
from tests.factories import AccountFactory, PaymentFactory, UserFactory

_BASE_URL = make_url(settings.db.url)
_TEST_DB_NAME = f"{_BASE_URL.database}_test"
_ADMIN_URL = _BASE_URL.set(database="postgres").render_as_string(
    hide_password=False
)
_TEST_URL = _BASE_URL.set(database=_TEST_DB_NAME).render_as_string(
    hide_password=False
)


async def _recreate_test_database() -> None:
    engine = create_async_engine(_ADMIN_URL, isolation_level="AUTOCOMMIT")
    async with engine.connect() as conn:
        await conn.execute(text(f'DROP DATABASE IF EXISTS "{_TEST_DB_NAME}"'))
        await conn.execute(text(f'CREATE DATABASE "{_TEST_DB_NAME}"'))
    await engine.dispose()

    schema_engine = create_async_engine(_TEST_URL)
    async with schema_engine.begin() as conn:
        await conn.run_sync(BaseModel.metadata.create_all)
    await schema_engine.dispose()


async def _drop_test_database() -> None:
    engine = create_async_engine(_ADMIN_URL, isolation_level="AUTOCOMMIT")
    async with engine.connect() as conn:
        await conn.execute(
            text(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE datname = :name AND pid <> pg_backend_pid()"
            ),
            {"name": _TEST_DB_NAME},
        )
        await conn.execute(text(f'DROP DATABASE IF EXISTS "{_TEST_DB_NAME}"'))
    await engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def test_database() -> Iterator[None]:
    """Create a dedicated test database for the run, drop it afterwards."""
    asyncio.run(_recreate_test_database())
    yield
    asyncio.run(_drop_test_database())


@pytest_asyncio.fixture
async def db_session(test_database: None) -> AsyncIterator[AsyncSession]:
    """One savepoint-joined session per test; rolled back at the end.

    Real service commits land on a savepoint inside an outer transaction
    that is rolled back, so tests stay isolated from one another.
    """
    engine = create_async_engine(_TEST_URL, poolclass=NullPool)
    connection = await engine.connect()
    transaction = await connection.begin()
    session = AsyncSession(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )
    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()
        await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    """HTTP client whose requests run against the test session."""

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        yield db_session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(
    db_session: AsyncSession,
) -> Callable[..., Awaitable[User]]:
    """Persist a User; keyword args override factory defaults."""

    async def _make(**kwargs: object) -> User:
        user: User = UserFactory.build(**kwargs)
        db_session.add(user)
        await db_session.commit()
        return user

    return _make


@pytest.fixture
def make_account(
    db_session: AsyncSession,
) -> Callable[..., Awaitable[Account]]:
    """Persist an Account owned by ``user``."""

    async def _make(user: User, **kwargs: object) -> Account:
        account: Account = AccountFactory.build(user_id=user.id, **kwargs)
        db_session.add(account)
        await db_session.commit()
        return account

    return _make


@pytest.fixture
def make_payment(
    db_session: AsyncSession,
) -> Callable[..., Awaitable[Payment]]:
    """Persist a Payment credited to ``account``."""

    async def _make(account: Account, **kwargs: object) -> Payment:
        payment: Payment = PaymentFactory.build(
            account_id=account.id, **kwargs
        )
        db_session.add(payment)
        await db_session.commit()
        return payment

    return _make


@pytest.fixture
def auth_header() -> Callable[[User], dict[str, str]]:
    """Build an Authorization header carrying a user's access token."""

    def _header(user: User) -> dict[str, str]:
        token = TokenRepository.create_access_token(user)
        return {"Authorization": f"Bearer {token}"}

    return _header


@pytest_asyncio.fixture
async def regular_user(make_user: Callable[..., Awaitable[User]]) -> User:
    return await make_user()


@pytest_asyncio.fixture
async def admin_user(make_user: Callable[..., Awaitable[User]]) -> User:
    return await make_user(role=Role.ADMIN)


@pytest_asyncio.fixture
async def superuser(make_user: Callable[..., Awaitable[User]]) -> User:
    return await make_user(is_superuser=True)
