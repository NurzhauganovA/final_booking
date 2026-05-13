from enum import Enum


class PropertyType(str, Enum):
    """High-level accommodation category (Booking-style filters)."""

    HOTEL = "hotel"
    APARTMENT = "apartment"
    RESORT = "resort"
    GUEST_HOUSE = "guest_house"
    HOSTEL = "hostel"
    BED_AND_BREAKFAST = "bed_and_breakfast"


class CancellationPolicy(str, Enum):
    """Typical cancellation buckets used on OTA sites."""

    FREE_CANCEL = "free_cancel"  # Free cancellation until a deadline
    MODERATE = "moderate"
    NON_REFUNDABLE = "non_refundable"


class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED_BY_GUEST = "cancelled_by_guest"
    CANCELLED_BY_PROPERTY = "cancelled_by_property"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class PaymentStatus(str, Enum):
    """Test gateway capture lifecycle."""

    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
