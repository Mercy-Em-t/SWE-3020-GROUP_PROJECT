from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_serializer
from datetime import datetime
from typing import Optional, List


class GuarantorCommitmentInput(BaseModel):
    """API Schema DTO: Incoming guarantor pledge payload attached to a loan application."""
    guarantor_member_id: int
    amount_guaranteed: float = Field(..., gt=0)


class LoanApplicationRequest(BaseModel):
    """API Schema DTO: Validated request body for submitting a new SACCO credit application."""
    member_id: int
    principal_amount: Decimal = Field(..., gt=0)
    duration_months: int = Field(..., ge=1, le=36)
    guarantors: List[GuarantorCommitmentInput] = []
    auto_approve: bool = False


class LoanVettingDecision(BaseModel):
    """API Schema DTO: Treasurer or admin approval decision payload for pending loans."""
    status: str = Field(..., pattern="^(APPROVED|REJECTED)$")
    review_notes: Optional[str] = None


class LoanEligibilityResponse(BaseModel):
    """API Schema DTO: Computed member borrowing ceiling and share-based eligibility result."""
    member_id: int
    total_shares: float
    max_borrowing_limit: float
    is_eligible: bool
    rejection_reason: Optional[str] = None


class LoanRepaymentRequest(BaseModel):
    """API Schema DTO: Validated loan repayment payload with external payment reference."""
    loan_id: int
    amount: Decimal = Field(..., gt=0)
    payment_reference: str = Field(..., min_length=1, max_length=60)


class LoanResponse(BaseModel):
    """API Schema DTO: Serialized loan record including borrower summary and guarantor count."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    member_id: int
    principal_amount: Decimal
    interest_rate: float
    duration_months: int
    total_repayable: float
    monthly_installment: Decimal
    balance_outstanding: float
    penalty_accumulated: float
    status: str
    created_at: datetime
    due_date: datetime
    # Enriched read-model fields for the admin approval queue / member views
    borrower_name: Optional[str] = None
    guarantor_count: int = 0

    @field_serializer("principal_amount", when_used="json")
    def serialize_principal(self, v: Decimal):
        return float(v)
