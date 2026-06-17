import uuid

from core.users import Role, UserRepository


async def test_create_and_get(db_session):
    repository = UserRepository(db_session)
    created = await repository.create(
        {
            "email": "repo@example.com",
            "hashed_password": "x",
            "role": Role.USER,
            "is_superuser": False,
        }
    )
    await db_session.commit()

    fetched = await repository.get(created.id)
    assert fetched is not None
    assert fetched.email == "repo@example.com"


async def test_get_by_email(db_session, make_user):
    user = await make_user(email="findme@example.com")
    repository = UserRepository(db_session)

    found = await repository.get_by_email("findme@example.com")
    assert found is not None
    assert found.id == user.id
    assert await repository.get_by_email("missing@example.com") is None


async def test_update_changes_fields(db_session, make_user):
    user = await make_user()
    repository = UserRepository(db_session)

    updated = await repository.update(user.id, {"first_name": "Renamed"})
    assert updated is not None
    assert updated.first_name == "Renamed"


async def test_delete_removes_user(db_session, make_user):
    user = await make_user()
    repository = UserRepository(db_session)

    await repository.delete(user.id)
    await db_session.commit()
    assert await repository.get(user.id) is None


async def test_get_with_accounts_eager_loads(
    db_session, make_user, make_account
):
    user = await make_user()
    await make_account(user)
    await make_account(user)
    repository = UserRepository(db_session)

    fetched = await repository.get_with_accounts(user.id)
    assert fetched is not None
    assert len(fetched.accounts) == 2


async def test_list_with_accounts(db_session, make_user, make_account):
    user = await make_user()
    await make_account(user)
    repository = UserRepository(db_session)

    users, total = await repository.list_with_accounts(limit=10, offset=0)
    assert total == 1
    assert len(users[0].accounts) == 1


async def test_get_missing_returns_none(db_session):
    repository = UserRepository(db_session)
    assert await repository.get(uuid.uuid4()) is None
