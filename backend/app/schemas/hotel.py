from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import CancellationPolicy


class AmenityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    category: str


class HotelPhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    url: str
    alt_text: str | None = None
    sort_order: int
    is_primary: bool


class RoomTypePhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    url: str
    sort_order: int


class RoomTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    size_sqm: int | None
    max_adults: int
    max_children: int
    bed_summary: str
    total_units: int
    base_price_per_night: Decimal
    currency: str
    cancellation_policy: str
    meal_plan_hint: str | None
    photos: list[RoomTypePhotoOut] = Field(default_factory=list)

    @field_validator("cancellation_policy", mode="before")
    @classmethod
    def cancellation_as_str(cls, v: Any) -> str:
        if isinstance(v, CancellationPolicy):
            return v.value
        return str(v)


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    score: Decimal
    title: str
    body: str
    stay_month_label: str | None
    author_name: str = Field(description="Reviewer display name")


class HotelSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    property_type: str
    city: str
    country: str
    tagline: str | None
    review_score: Decimal | None
    review_count: int
    default_currency: str
    primary_photo_url: str | None = None
    from_price_per_night: Decimal | None = Field(
        default=None, description="Lowest room-type base price for this property"
    )


class HotelDetail(HotelSummary):
    star_rating: Decimal | None
    address_line: str
    region: str | None
    postal_code: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    description: str
    check_in_from: str
    check_out_until: str
    phone_public: str | None
    email_public: str | None
    photos: list[HotelPhotoOut] = Field(default_factory=list)
    amenities: list[AmenityOut] = Field(default_factory=list)
    room_types: list[RoomTypeOut] = Field(default_factory=list)
    reviews: list[ReviewOut] = Field(default_factory=list)
