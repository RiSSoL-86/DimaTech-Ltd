import uuid

from pydantic import BaseModel

from core.users import Role


class TokenPayload(BaseModel):
    """Claims carried inside an access token."""

    sub: uuid.UUID
    email: str
    role: Role
    is_active: bool
    is_superuser: bool


class TokenPair(BaseModel):
    """A freshly issued access token together with its refresh token."""

    access_token: str
    refresh_token: str
