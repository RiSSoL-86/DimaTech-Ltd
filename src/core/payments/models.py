import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.accounts.models import MONEY
from core.common import BaseModel

if TYPE_CHECKING:
    from core.accounts.models import Account


class Payment(BaseModel):
    """A single top-up of an account, mirrored from a payment system."""

    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    transaction_id: Mapped[uuid.UUID] = mapped_column(
        unique=True,
        index=True,
        nullable=False,
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    amount: Mapped[Decimal] = mapped_column(
        MONEY,
        nullable=False,
    )
    account: Mapped["Account"] = relationship(
        "Account",
        back_populates="payments",
        lazy="raise",
    )
