import uuid

from core.tokens import TokenRepository
from core.users import Role, User


def _build_user() -> User:
    return User(
        id=uuid.uuid4(),
        email="token@example.com",
        hashed_password="x",
        is_active=True,
        is_superuser=False,
        is_verified=False,
        role=Role.USER,
    )


def test_access_token_roundtrip_preserves_claims():
    user = _build_user()
    token = TokenRepository.create_access_token(user)
    payload = TokenRepository.decode_access_token(token)
    assert payload is not None
    assert payload.sub == user.id
    assert payload.email == user.email
    assert payload.role == Role.USER
    assert payload.is_superuser is False


def test_decode_rejects_garbage_and_tampered_tokens():
    token = TokenRepository.create_access_token(_build_user())
    assert TokenRepository.decode_access_token("not.a.token") is None
    assert TokenRepository.decode_access_token(token + "tampered") is None
