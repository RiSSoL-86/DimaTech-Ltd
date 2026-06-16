import uuid

from core.payments import PaymentRepository


async def test_get_by_transaction_id(
    db_session, make_user, make_account, make_payment
):
    user = await make_user()
    account = await make_account(user)
    transaction_id = uuid.uuid4()
    await make_payment(account, transaction_id=transaction_id)
    repository = PaymentRepository(db_session)

    found = await repository.get_by_transaction_id(transaction_id)
    assert found is not None
    assert found.transaction_id == transaction_id
    assert await repository.get_by_transaction_id(uuid.uuid4()) is None


async def test_list_by_user_joins_through_accounts(
    db_session, make_user, make_account, make_payment
):
    user = await make_user()
    other = await make_user()
    owned = await make_account(user)
    foreign = await make_account(other)
    await make_payment(owned)
    await make_payment(owned)
    await make_payment(foreign)
    repository = PaymentRepository(db_session)

    _, total = await repository.list_by_user(user.id, limit=10, offset=0)
    assert total == 2


async def test_list_by_account(
    db_session, make_user, make_account, make_payment
):
    user = await make_user()
    account = await make_account(user)
    await make_payment(account)
    await make_payment(account)
    repository = PaymentRepository(db_session)

    _, total = await repository.list_by_account(account.id, limit=10, offset=0)
    assert total == 2


async def test_get_with_account_eager_loads(
    db_session, make_user, make_account, make_payment
):
    user = await make_user()
    account = await make_account(user)
    payment = await make_payment(account)
    repository = PaymentRepository(db_session)

    found = await repository.get_with_account(payment.id)
    assert found is not None
    assert found.account.id == account.id
