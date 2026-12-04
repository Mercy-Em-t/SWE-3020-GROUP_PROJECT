from typing import Optional, List
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.entities import SavingsAccount, LedgerTransaction, TransactionType

CENT = Decimal("0.01")


def quantize_money(amount: Decimal) -> Decimal:
    return Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP)

class LedgerRepository(BaseRepository[SavingsAccount]):
    """Persistence Repository: Atomic ledger operations across member savings accounts and transactions."""
    def __init__(self, db: Session):
        super().__init__(SavingsAccount, db)

    def get_by_member_id(self, member_id: int) -> Optional[SavingsAccount]:
        return self.db.query(SavingsAccount).filter(SavingsAccount.member_id == member_id).first()

    def get_by_idempotency_key(
        self, account_id: int, idempotency_key: str
    ) -> Optional[LedgerTransaction]:
        return self.db.query(LedgerTransaction).filter(
            LedgerTransaction.account_id == account_id,
            LedgerTransaction.idempotency_key == idempotency_key
        ).first()

    def get_by_reference_code(self, reference_code: str) -> Optional[LedgerTransaction]:
        return self.db.query(LedgerTransaction).filter(
            LedgerTransaction.reference_code == reference_code
        ).first()

    def record_deposit(
        self,
        account_id: int,
        amount: Decimal,
        reference_code: str,
        description: str,
        idempotency_key: Optional[str] = None
    ) -> LedgerTransaction:
        """
        Enforce ACID Atomicity:
        1. Lock & increment SavingsAccount balance and shares.
        2. Append immutable record to LedgerTransaction table.
        """
        account = self.get_by_id(account_id)
        if not account:
            raise ValueError(f"Account with ID {account_id} not found.")

        amount = quantize_money(amount)
        account.total_savings = quantize_money(account.total_savings + amount)
        account.total_shares = quantize_money(account.total_shares + amount)

        transaction = LedgerTransaction(
            account_id=account.id,
            transaction_type=TransactionType.DEPOSIT.value,
            amount=amount,
            balance_after=account.total_savings,
            reference_code=reference_code,
            idempotency_key=idempotency_key,
            description=description
        )
        self.db.add(transaction)
        self.db.flush()
        self.db.refresh(transaction)
        self.db.refresh(account)
        return transaction

    def record_loan_transaction(
        self,
        account_id: int,
        loan_id: int,
        transaction_type: TransactionType,
        amount: Decimal,
        balance_after: Decimal,
        reference_code: str,
        description: str
    ) -> LedgerTransaction:
        transaction = LedgerTransaction(
            account_id=account_id,
            loan_id=loan_id,
            transaction_type=transaction_type.value,
            amount=quantize_money(amount),
            balance_after=quantize_money(balance_after),
            reference_code=reference_code,
            description=description
        )
        self.db.add(transaction)
        self.db.flush()
        self.db.refresh(transaction)
        return transaction

    def get_account_transactions(self, account_id: int, limit: int = 50) -> List[LedgerTransaction]:
        return self.db.query(LedgerTransaction)\
            .filter(LedgerTransaction.account_id == account_id)\
            .order_by(LedgerTransaction.timestamp.desc())\
            .limit(limit).all()

    def get_all_transactions(self, limit: int = 100) -> List[LedgerTransaction]:
        return self.db.query(LedgerTransaction)\
            .order_by(LedgerTransaction.timestamp.desc())\
            .limit(limit).all()
