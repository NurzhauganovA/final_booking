from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class NightlyAvailability(BaseModel):
    """Sold vs capacity for one calendar night (hotel night = stay date)."""

    date: date
    sold_units: int
    total_units: int
    available_units: int


class AvailabilityOut(BaseModel):
    room_type_id: int
    nightly: list[NightlyAvailability]


class BookingCreate(BaseModel):
    room_type_id: int
    check_in: date
    check_out: date
    num_rooms: int = Field(default=1, ge=1, le=20)
    adults: int = Field(ge=1, le=30)
    children: int = Field(default=0, ge=0, le=30)
    guest_special_requests: str | None = Field(default=None, max_length=2000)
    contact_email: str | None = Field(default=None, max_length=255)
    contact_phone: str | None = Field(default=None, max_length=40)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_type_id: int
    room_type_name: str
    hotel_name: str
    check_in: date
    check_out: date
    num_rooms: int
    adults: int
    children: int
    status: str
    total_price: Decimal
    currency: str
    guest_special_requests: str | None
    contact_email: str | None
    contact_phone: str | None
    created_at: datetime | None
