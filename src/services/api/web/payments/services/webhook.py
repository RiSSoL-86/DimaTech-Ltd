from decimal import Decimal
from typing import final, override

from sqlalchemy.exc import IntegrityError

from core.accounts import AccountRepository
from core.payments import Payment, PaymentRepository
from core.users import UserRepository
from services.api.common.services import BaseService
from services.api.web.payments.schemas import WebhookRequest


@final
class ProcessWebhookService(BaseService):
    """Record a payment and credit the account, idempotently.

    A repeated transaction_id returns the stored payment without
    crediting again. Returns None when the user is unknown or the
    account belongs to a different user.
    """

    @override
    async def execute(self, data: WebhookRequest) -> Payment | None:
        payment_repository = PaymentRepository(self.session)
        existing_payment = await payment_repository.get_by_transaction_id(
            data.transaction_id,
        )
        if existing_payment is not None:
            return existing_payment

        user_repository = UserRepository(self.session)
        user = await user_repository.get(data.user_id)
        if user is None:
            return None

        account_repository = AccountRepository(self.session)
        try:
            account = await account_repository.get(data.account_id)
            if account is None:
                account = await account_repository.create(
                    {
                        "id": data.account_id,
                        "user_id": data.user_id,
                        "balance": Decimal("0"),
                    }
                )
            elif account.user_id != data.user_id:
                return None
            payment = await payment_repository.create(
                {
                    "transaction_id": data.transaction_id,
                    "account_id": account.id,
                    "amount": data.amount,
                }
            )
            await account_repository.credit(account.id, data.amount)
            await self.session.commit()
        except IntegrityError:
            # A concurrent request already recorded this transaction.
            await self.session.rollback()
            return await payment_repository.get_by_transaction_id(
                data.transaction_id,
            )
        return payment
