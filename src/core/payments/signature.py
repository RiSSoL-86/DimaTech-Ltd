import hashlib
import hmac
import uuid
from decimal import Decimal

from app_settings import settings


def make_signature(
    account_id: uuid.UUID,
    amount: Decimal,
    transaction_id: uuid.UUID,
    user_id: uuid.UUID,
) -> str:
    """Build the webhook signature.

    SHA256 over the field values concatenated in alphabetical order of
    keys (account_id, amount, transaction_id, user_id) followed by the
    configured secret key. ``amount`` is concatenated as its decimal
    string, so the sender must sign the same representation it transmits
    (the schema caps it at 2 decimal places).
    """
    base = (
        f"{account_id}{amount}{transaction_id}"
        f"{user_id}{settings.security.webhook_secret_key}"
    )
    return hashlib.sha256(base.encode()).hexdigest()


def verify_signature(
    account_id: uuid.UUID,
    amount: Decimal,
    transaction_id: uuid.UUID,
    user_id: uuid.UUID,
    signature: str,
) -> bool:
    """Constant-time check of a provided signature against the expected."""
    expected = make_signature(account_id, amount, transaction_id, user_id)
    return hmac.compare_digest(expected, signature)
