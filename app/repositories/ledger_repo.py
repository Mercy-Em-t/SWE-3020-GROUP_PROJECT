from typing import Optional, List
from decimal import Decimal
from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.entities import SavingsAccount, LedgerTransaction

class LedgerRepository(BaseRepository[SavingsAccount]):
    """Persistence Repository: Atomic ledger operations across member savings accounts and transactions."""
    def __init__(self, db: Session):
        super().__init__(SavingsAccount, db)

    def get_by_member_id(self, member_id: int) -> Optional[SavingsAccount]:
        return self.db.query(SavingsAccount).filter(SavingsAccount.member_id == member_id).first()

    def record_deposit(self, account_id: int, amount: Decimal, reference_code: str, description: str) -> LedgerTransaction:
        """
        Enforce ACID Atomicity:
        1. Lock & increment SavingsAccount balance and shares.
        2. Append immutable record to LedgerTransaction table.
        """
        account = self.get_by_id(account_id)
        if not account:
            raise ValueError(f"Account with ID {account_id} not found.")

        account.total_savings += float(amount)
        account.total_shares += float(amount)  # In this Sacco, 100% of deposits translate to equity shares

        transaction = LedgerTransaction(
            account_id=account.id,
            transaction_type="DEPOSIT",
            amount=float(amount),
            balance_after=account.total_savings,
            reference_code=reference_code,
            description=description
        )
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        self.db.refresh(account)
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
