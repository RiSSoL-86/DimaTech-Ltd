from decimal import Decimal

from core.accounts import AccountRepository


async def test_create_and_list_by_user(db_session, make_user):
    user = await make_user()
    repository = AccountRepository(db_session)
    await repository.create({"user_id": user.id, "balance": Decimal("0")})
    await db_session.commit()

    accounts, total = await repository.list_by_user(
        user.id, limit=10, offset=0
    )
    assert total == 1
    assert accounts[0].user_id == user.id


async def test_list_by_user_eager_loads_payments(
    db_session, make_user, make_account, make_payment
):
    user = await make_user()
    account = await make_account(user)
    await make_payment(account)
    await make_payment(account)
    repository = AccountRepository(db_session)

    accounts, total = await repository.list_by_user(
        user.id, limit=10, offset=0
    )
    assert total == 1
    assert len(accounts[0].payments) == 2


async def test_list_by_user_is_scoped(db_session, make_user, make_account):
    user = await make_user()
    other = await make_user()
    await make_account(user)
    await make_account(other)
    repository = AccountRepository(db_session)

    _, total = await repository.list_by_user(user.id, limit=10, offset=0)
    assert total == 1


async def test_update_balance(db_session, make_user, make_account):
    user = await make_user()
    account = await make_account(user, balance=Decimal("10"))
    repository = AccountRepository(db_session)

    updated = await repository.update(account.id, {"balance": Decimal("100")})
    assert updated is not None
    assert updated.balance == Decimal("100")
