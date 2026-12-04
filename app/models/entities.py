from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Numeric, UniqueConstraint
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class UserRole(str, enum.Enum):
    """Domain Enumeration: Authorized RBAC roles across the SACCO platform."""
    MEMBER = "member"
    TREASURER = "treasurer"
    ADMIN = "admin"


class TransactionType(str, enum.Enum):
    """Domain Enumeration: Categorized ledger journal entry types."""
    DEPOSIT = "DEPOSIT"
    LOAN_DISBURSEMENT = "LOAN_DISBURSEMENT"
    LOAN_REPAYMENT = "LOAN_REPAYMENT"
    PENALTY = "PENALTY"


class LoanStatus(str, enum.Enum):
    """Domain Enumeration: Finite lifecycle states for SACCO credit facilities."""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DISBURSED = "DISBURSED"
    CLOSED = "CLOSED"


class GuarantorStatus(str, enum.Enum):
    """Domain Enumeration: Approval states for peer loan guarantor commitments."""
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"


class Member(Base):
    """Domain Entity: Core SACCO member profile, credentials, and RBAC identity."""
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(120), unique=True, index=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    role = Column(String(20), default=UserRole.MEMBER.value, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=utc_now)

    account = relationship("SavingsAccount", back_populates="member", uselist=False)
    loans = relationship("Loan", back_populates="borrower")

class SavingsAccount(Base):
    """Domain Entity: Member savings balance and equity share capital ledger header."""
    __tablename__ = "savings_accounts"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id"), unique=True, nullable=False)
    total_shares = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_savings = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    member = relationship("Member", back_populates="account")
    transactions = relationship("LedgerTransaction", back_populates="account")


class LedgerTransaction(Base):
    """Domain Entity: Immutable append-only journal transaction record for auditing."""
    __tablename__ = "ledger_transactions"
    __table_args__ = (
        UniqueConstraint("account_id", "idempotency_key", name="uq_ledger_account_idempotency"),
    )

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("savings_accounts.id"), nullable=False)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=True)
    transaction_type = Column(String(30), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    balance_after = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    reference_code = Column(String(60), unique=True, index=True, nullable=False)
    idempotency_key = Column(String(100), index=True, nullable=True)
    description = Column(String(255), nullable=True)
    timestamp = Column(DateTime, default=utc_now, nullable=False)

    account = relationship("SavingsAccount", back_populates="transactions")


class Loan(Base):
    """Domain Entity: Member credit facility record tracking principal, interest, and status."""
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    principal_amount = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    interest_rate = Column(Float, nullable=False)
    duration_months = Column(Integer, nullable=False)
    monthly_installment = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_repayable = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    balance_outstanding = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    penalty_accumulated = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    status = Column(String(20), default=LoanStatus.PENDING.value, nullable=False)
    created_at = Column(DateTime, default=utc_now)
    due_date = Column(DateTime, nullable=False)

    borrower = relationship("Member", back_populates="loans")
    guarantors = relationship("GuarantorCommitment", back_populates="loan")


class GuarantorCommitment(Base):
    """Domain Entity: Co-guarantor pledge linking a peer member to a borrower's loan."""
    __tablename__ = "guarantor_commitments"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=False)
    guarantor_member_id = Column(Integer, ForeignKey("members.id"), nullable=False)
    amount_guaranteed = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    status = Column(String(20), default=GuarantorStatus.PENDING.value, nullable=False)
    responded_at = Column(DateTime, nullable=True)

    loan = relationship("Loan", back_populates="guarantors")
    guarantor = relationship("Member")


class AuditLog(Base):
    """Domain Entity: Tamper-evident security and operational event audit log entry."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_email = Column(String(120), nullable=False)
    action = Column(String(80), nullable=False)
    entity_name = Column(String(80), nullable=False)
    entity_id = Column(Integer, nullable=True)
    delta = Column(Text, nullable=True)
    ip_address = Column(String(45), default="127.0.0.1")
    timestamp = Column(DateTime, default=utc_now, nullable=False)
