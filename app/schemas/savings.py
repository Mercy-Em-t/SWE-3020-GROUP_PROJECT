from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_serializer
from datetime import datetime
from typing import Optional

class DepositRequest(BaseModel):
    """API Schema DTO: Validated inbound deposit request specifying channel and Decimal amount."""
    member_id: int
    amount: Decimal = Field(..., gt=0, description="Deposit amount must be strictly greater than 0")
    phone_number: str = Field(..., pattern=r"^\+?[0-9]{10,15}$")
    payment_channel: Optional[str] = "mpesa"  # "mpesa" or "bank"
    idempotency_key: Optional[str] = Field(default=None, min_length=1, max_length=100)

class DepositResponse(BaseModel):
    """API Schema DTO: Deposit confirmation payload reporting updated ledger balances."""
    success: bool
    reference_code: str
    amount: Decimal
    new_savings_balance: Decimal
    new_total_shares: float
    timestamp: datetime
    message: str

    @field_serializer("amount", "new_savings_balance", when_used="json")
    def serialize_amounts(self, v: Decimal):
        return float(v)

class SavingsAccountSummary(BaseModel):
    """API Schema DTO: Member savings equity snapshot including computed borrowing limit."""
    model_config = ConfigDict(from_attributes=True)

    member_id: int
    total_savings: float
    total_shares: float
    borrowing_limit: float
    updated_at: datetime

class LedgerTransactionResponse(BaseModel):
    """API Schema DTO: Serialized immutable ledger transaction entry for statement views."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    transaction_type: str
    amount: Decimal
    balance_after: float
    reference_code: str
    description: Optional[str]
    timestamp: datetime
    member_name: Optional[str] = None

    @field_serializer("amount", when_used="json")
    def serialize_amount(self, v: Decimal):
        return float(v)


class GroupFinancialSummary(BaseModel):
    """API Schema DTO: Aggregated SACCO dashboard metrics for treasury and admin views."""
    total_group_savings: float
    pending_loan_approvals: int
    total_members: int
    recent_transactions_count: int
