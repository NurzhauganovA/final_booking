from decimal import Decimal

from pydantic import BaseModel, Field


class RoomCardOut(BaseModel):
    """Flattened room product for listing grids (maps to legacy UI cards)."""

    id: int = Field(description="room_type.id")
    hotel_slug: str
    hotel_name: str
    name: str
    description: str
    size_sqm: int | None
    max_occupancy: int
    base_price_per_night: Decimal
    currency: str
    image: str
    image_lg: str
    amenity_names: list[str] = Field(default_factory=list)


class RoomDetailOut(RoomCardOut):
    tagline: str | None
    hotel_description: str
    address_line: str
    city: str
    country: str
    check_in_from: str
    check_out_until: str
    cancellation_policy: str
    cancellation_label: str
    meal_plan_hint: str | None
    hotel_rules: list[str]
