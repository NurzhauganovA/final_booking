from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TestPaymentIn(BaseModel):
    """Test checkout: card data is processed once and never stored as full PAN."""

    card_number: str = Field(..., min_length=8, max_length=23)
    cardholder_name: str = Field(..., min_length=2, max_length=120)
    exp_month: int = Field(..., ge=1, le=12)
    exp_year: int = Field(..., ge=2024, le=2100)

    @field_validator("cardholder_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        return v.strip()


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int
    amount: Decimal
    currency: str
    status: str
    provider: str
    pan_masked: str
    pan_last_four: str
    pan_bin: str | None
    cardholder_name: str
    exp_month: int
    exp_year: int
    failure_reason: str | None
    created_at: datetime | None


class CheckoutInfoOut(BaseModel):
    booking_id: int
    status: str
    amount: Decimal
    currency: str
    room_type_name: str
    hotel_name: str
    check_in: date
    check_out: date
