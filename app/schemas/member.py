from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

EMAIL_REGEX = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class MemberRegisterRequest(BaseModel):
    """API Schema DTO: Validated self-registration payload for new SACCO members."""
    email: str = Field(
        ...,
        pattern=EMAIL_REGEX,
        examples=["mercy@sacco.org"]
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=150,
        examples=["Mercy Emurugat"]
    )
    phone_number: str = Field(
        ...,
        pattern=r"^\+?[0-9]{10,15}$",
        examples=["+254712345678"]
    )
    password: str = Field(
        ...,
        min_length=6,
        examples=["MemberPass123!"]
    )
    # Accepted for backwards compatibility but IGNORED: public self-registration
    # always creates a plain member. Elevated roles are granted via POST /members (admin only).
    role: Optional[str] = "member"


class AdminMemberCreateRequest(BaseModel):
    """Admin-initiated onboarding from the Member Register screen."""
    full_name: str = Field(..., min_length=2, max_length=150)
    phone_number: str = Field(..., pattern=r"^\+?[0-9]{10,15}$")
    email: Optional[str] = Field(None, pattern=EMAIL_REGEX)
    role: str = Field("member", pattern="^(member|treasurer|admin)$")


class AdminMemberCreateResponse(BaseModel):
    """API Schema DTO: Newly onboarded member summary including issued temporary password."""
    id: int
    email: str
    full_name: str
    phone_number: str
    role: str
    temporary_password: str


class MemberDirectoryEntry(BaseModel):
    """Minimal public directory entry (no balances) used for guarantor selection."""
    id: int
    full_name: str


class MemberLoginRequest(BaseModel):
    """API Schema DTO: Authentication request accepting email, phone, or generic identifier."""
    email: Optional[str] = None
    phone_number: Optional[str] = None
    identifier: Optional[str] = None
    password: str


class TokenResponse(BaseModel):
    """API Schema DTO: Issued JWT bearer token and authenticated member identity claims."""
    access_token: str
    token_type: str = "bearer"
    role: str
    email: str
    member_id: int
    full_name: Optional[str] = None


class MemberResponse(BaseModel):
    """API Schema DTO: Public member profile representation without sensitive credentials."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    phone_number: str
    role: str
    created_at: datetime


class MemberDetailResponse(BaseModel):
    """API Schema DTO: Enriched member profile combining identity with savings and share totals."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    phone_number: str
    role: str
    total_savings: float = 0.0
    total_shares: float = 0.0
    created_at: datetime
