from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTableUUID
from sqlalchemy import Enum as SAEnum
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.accounts.models import Account
from core.common import BaseModel
from core.users.choices import Role


class User(SQLAlchemyBaseUserTableUUID, BaseModel):
    """System user."""

    __tablename__ = "users"

    first_name: Mapped[str | None] = mapped_column(
        String(length=80),
        nullable=True,
    )
    last_name: Mapped[str | None] = mapped_column(
        String(length=80),
        nullable=True,
    )
    role: Mapped[Role] = mapped_column(
        SAEnum(Role, name="user_role", native_enum=False, length=20),
        default=Role.USER,
        nullable=False,
    )
    accounts: Mapped[list[Account]] = relationship(
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
