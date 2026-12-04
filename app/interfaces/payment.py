from abc import ABC, abstractmethod
from decimal import Decimal
from pydantic import BaseModel, field_serializer
from typing import Optional

class PaymentResult(BaseModel):
    """Interface Contract DTO: Standardized response envelope returned by payment gateway adapters."""
    success: bool
    transaction_reference: str
    amount: Decimal
    message: str
    raw_response: Optional[dict] = None

    @field_serializer("amount", when_used="json")
    def serialize_amount(self, v: Decimal):
        return float(v)

class IPaymentGateway(ABC):
    """
    Open/Closed Principle (OCP) & Interface Segregation (ISP):
    Pluggable payment provider contract.
    """
    @abstractmethod
    async def initiate_deposit(self, phone_number: str, amount: Decimal, reference: str) -> PaymentResult:
        """Trigger an inbound contribution/deposit via STK push or bank wire."""
        pass

    @abstractmethod
    async def disburse_funds(self, phone_number: str, amount: Decimal, reference: str) -> PaymentResult:
        """Trigger an outbound B2C loan disbursement."""
        pass
