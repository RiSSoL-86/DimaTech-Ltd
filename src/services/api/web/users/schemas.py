import uuid

from pydantic import EmailStr, Field, computed_field

from core.users import Role
from services.api.common.schemas import CamelCaseModel
from services.api.web.accounts.schemas import AccountRead


class UserRead(CamelCaseModel):
    id: uuid.UUID
    email: EmailStr
    is_active: bool
    is_superuser: bool
    is_verified: bool
    role: Role
    first_name: str | None = None
    last_name: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def full_name(self) -> str | None:
        parts = [part for part in (self.first_name, self.last_name) if part]
        return " ".join(parts) or None


class UserWithAccounts(UserRead):
    """User representation enriched with their accounts and balances."""

    accounts: list[AccountRead] = Field(default_factory=list)


class CreateUserRequest(CamelCaseModel):
    """Payload an admin sends to create a user."""

    email: EmailStr
    password: str = Field(min_length=8)
    first_name: str | None = None
    last_name: str | None = None
    role: Role = Role.USER


class ProfileUpdate(CamelCaseModel):
    """Fields a user may change on their own profile."""

    first_name: str | None = None
    last_name: str | None = None


class UserUpdate(CamelCaseModel):
    """Privileged update: an admin may change these on any user."""

    email: EmailStr | None = None
    role: Role | None = None
    is_active: bool | None = None
    first_name: str | None = None
    last_name: str | None = None
