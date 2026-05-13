from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MenuItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: Decimal
    currency: str


class MenuCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sort_order: int
    items: list[MenuItemOut]


class RestaurantLineIn(BaseModel):
    menu_item_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=20)


class RestaurantBookingCreate(BaseModel):
    booking_date: date
    booking_time: str = Field(pattern=r"^\d{1,2}:\d{2}$", description="HH:MM 24h")
    party_size: int = Field(ge=1, le=20)
    notes: str | None = Field(default=None, max_length=2000)
    lines: list[RestaurantLineIn] = Field(min_length=1, max_length=30)


class RestaurantLineOut(BaseModel):
    menu_item_name: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal


class RestaurantBookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_date: date
    booking_time: str
    party_size: int
    status: str
    total_price: Decimal
    currency: str
    notes: str | None
    lines: list[RestaurantLineOut]
    created_at: datetime | None


class ServiceCheckoutOut(BaseModel):
    kind: Literal["restaurant", "spa"]
    booking_id: int
    status: str
    amount: Decimal
    currency: str
    title: str
    subtitle: str


class ServicePaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    restaurant_booking_id: int | None
    spa_booking_id: int | None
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


class SpaTreatmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    duration_minutes: int
    price: Decimal
    currency: str


class SpaBookingCreate(BaseModel):
    treatment_id: int = Field(ge=1)
    start_at: datetime
    notes: str | None = Field(default=None, max_length=2000)


class SpaBookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    treatment_name: str
    duration_minutes: int
    start_at: datetime
    status: str
    total_price: Decimal
    currency: str
    notes: str | None
    created_at: datetime | None
