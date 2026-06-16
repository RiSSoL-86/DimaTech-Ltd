import uuid
from decimal import Decimal

import factory

from core.accounts import Account
from core.payments import Payment, make_signature
from core.users import Role, User
from services.api.common.security import password_helper

# Plaintext behind every UserFactory hash, for logging in during tests.
DEFAULT_PASSWORD = "password123"


class UserFactory(factory.Factory):
    """Build (unsaved) User instances with a known password."""

    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    hashed_password = factory.LazyFunction(
        lambda: password_helper.hash(DEFAULT_PASSWORD),
    )
    is_active = True
    is_superuser = False
    is_verified = False
    role = Role.USER
    first_name = None
    last_name = None


class AccountFactory(factory.Factory):
    """Build (unsaved) Account instances; pass ``user_id``."""

    class Meta:
        model = Account

    balance = Decimal("0")


class PaymentFactory(factory.Factory):
    """Build (unsaved) Payment instances; pass ``account_id``."""

    class Meta:
        model = Payment

    transaction_id = factory.LazyFunction(uuid.uuid4)
    amount = Decimal("100.00")


def webhook_payload(
    user_id: uuid.UUID,
    account_id: uuid.UUID | None = None,
    amount: int = 100,
    transaction_id: uuid.UUID | None = None,
) -> dict[str, object]:
    """Build a correctly-signed webhook body (camelCase, ready to POST)."""
    account_id = account_id if account_id is not None else uuid.uuid4()
    transaction_id = (
        transaction_id if transaction_id is not None else uuid.uuid4()
    )
    signature = make_signature(
        account_id=account_id,
        amount=Decimal(str(amount)),
        transaction_id=transaction_id,
        user_id=user_id,
    )
    return {
        "transactionId": str(transaction_id),
        "accountId": str(account_id),
        "userId": str(user_id),
        "amount": amount,
        "signature": signature,
    }
