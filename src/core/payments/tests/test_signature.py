import hashlib
import uuid
from decimal import Decimal

from app_settings import settings
from core.payments import make_signature, verify_signature


def test_make_signature_follows_formula():
    account_id = uuid.uuid4()
    transaction_id = uuid.uuid4()
    user_id = uuid.uuid4()
    amount = Decimal("100")
    expected = hashlib.sha256(
        f"{account_id}{amount}{transaction_id}{user_id}"
        f"{settings.security.webhook_secret_key}".encode()
    ).hexdigest()
    actual = make_signature(
        account_id=account_id,
        amount=amount,
        transaction_id=transaction_id,
        user_id=user_id,
    )
    assert actual == expected


def test_verify_signature_accepts_valid_and_rejects_invalid():
    account_id = uuid.uuid4()
    transaction_id = uuid.uuid4()
    user_id = uuid.uuid4()
    amount = Decimal("50")
    signature = make_signature(
        account_id=account_id,
        amount=amount,
        transaction_id=transaction_id,
        user_id=user_id,
    )
    assert verify_signature(
        account_id=account_id,
        amount=amount,
        transaction_id=transaction_id,
        user_id=user_id,
        signature=signature,
    )
    assert not verify_signature(
        account_id=account_id,
        amount=amount,
        transaction_id=transaction_id,
        user_id=user_id,
        signature="deadbeef",
    )
