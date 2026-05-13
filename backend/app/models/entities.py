from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import BookingStatus, CancellationPolicy, PaymentStatus, PropertyType

if TYPE_CHECKING:
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    bookings: Mapped[list[Booking]] = relationship(back_populates="user")
    reviews: Mapped[list[Review]] = relationship(back_populates="user")
    restaurant_bookings: Mapped[list["RestaurantBooking"]] = relationship(back_populates="user")
    spa_bookings: Mapped[list["SpaBooking"]] = relationship(back_populates="user")


class Hotel(Base):
    """
    Property listing: one physical address, many room products (room types).
    Mirrors Booking's property page (photos, facilities, policies).
    """

    __tablename__ = "hotels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    slug: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)

    property_type: Mapped[PropertyType] = mapped_column(
        Enum(
            PropertyType,
            name="property_type_enum",
            values_callable=lambda obj: [m.value for m in obj],
        ),
        nullable=False,
    )
    star_rating: Mapped[Decimal | None] = mapped_column(Numeric(2, 1))  # e.g. 4.5
    review_score: Mapped[Decimal | None] = mapped_column(Numeric(3, 1))  # e.g. 8.7 / 10
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    address_line: Mapped[str] = mapped_column(String(400), nullable=False)
    city: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    region: Mapped[str | None] = mapped_column(String(120))
    country: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    postal_code: Mapped[str | None] = mapped_column(String(32))

    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))

    tagline: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str] = mapped_column(Text, nullable=False)

    check_in_from: Mapped[time] = mapped_column(Time, nullable=False)
    check_out_until: Mapped[time] = mapped_column(Time, nullable=False)

    default_currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    phone_public: Mapped[str | None] = mapped_column(String(60))
    email_public: Mapped[str | None] = mapped_column(String(255))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    photos: Mapped[list[HotelPhoto]] = relationship(
        back_populates="hotel",
        order_by="HotelPhoto.sort_order",
        cascade="all, delete-orphan",
    )
    room_types: Mapped[list[RoomType]] = relationship(back_populates="hotel", cascade="all, delete-orphan")
    amenities: Mapped[list[Amenity]] = relationship(secondary="hotel_amenities", back_populates="hotels")
    reviews: Mapped[list[Review]] = relationship(back_populates="hotel", cascade="all, delete-orphan")


class HotelPhoto(Base):
    __tablename__ = "hotel_photos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), nullable=False)
    url: Mapped[str] = mapped_column(String(800), nullable=False)
    alt_text: Mapped[str | None] = mapped_column(String(300))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    hotel: Mapped[Hotel] = relationship(back_populates="photos")


class Amenity(Base):
    """Reusable facility catalog (Wi‑Fi, pool, parking…)."""

    __tablename__ = "amenities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)  # e.g. "bathroom", "outdoors"

    hotels: Mapped[list[Hotel]] = relationship(secondary="hotel_amenities", back_populates="amenities")


class HotelAmenity(Base):
    __tablename__ = "hotel_amenities"

    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), primary_key=True)
    amenity_id: Mapped[int] = mapped_column(ForeignKey("amenities.id", ondelete="CASCADE"), primary_key=True)


class RoomType(Base):
    """
    Sellable product: e.g. "Deluxe King Room — City View".
    total_units = how many identical rooms exist (Booking's inventory / "only 2 left").
    """

    __tablename__ = "room_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), index=True, nullable=False)

    name: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    size_sqm: Mapped[int | None] = mapped_column(Integer)
    max_adults: Mapped[int] = mapped_column(Integer, nullable=False)
    max_children: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bed_summary: Mapped[str] = mapped_column(String(200), nullable=False)

    total_units: Mapped[int] = mapped_column(Integer, nullable=False)  # physical inventory
    base_price_per_night: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)

    cancellation_policy: Mapped[CancellationPolicy] = mapped_column(
        Enum(
            CancellationPolicy,
            name="cancellation_policy_enum",
            values_callable=lambda obj: [m.value for m in obj],
        ),
        nullable=False,
    )
    meal_plan_hint: Mapped[str | None] = mapped_column(String(200))  # e.g. "Breakfast included"

    hotel: Mapped[Hotel] = relationship(back_populates="room_types")
    photos: Mapped[list[RoomTypePhoto]] = relationship(
        back_populates="room_type",
        order_by="RoomTypePhoto.sort_order",
        cascade="all, delete-orphan",
    )
    bookings: Mapped[list[Booking]] = relationship(back_populates="room_type")


class RoomTypePhoto(Base):
    __tablename__ = "room_type_photos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_type_id: Mapped[int] = mapped_column(ForeignKey("room_types.id", ondelete="CASCADE"), nullable=False)
    url: Mapped[str] = mapped_column(String(800), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    room_type: Mapped[RoomType] = relationship(back_populates="photos")


class Booking(Base):
    """
    Reservation line: dates, guest counts, number of rooms, price snapshot.
    Availability is derived: overlapping confirmed/pending bookings consume inventory.
    """

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False)
    room_type_id: Mapped[int] = mapped_column(ForeignKey("room_types.id", ondelete="RESTRICT"), index=True, nullable=False)

    check_in: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    check_out: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    num_rooms: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    adults: Mapped[int] = mapped_column(Integer, nullable=False)
    children: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    status: Mapped[BookingStatus] = mapped_column(
        Enum(
            BookingStatus,
            name="booking_status_enum",
            values_callable=lambda obj: [m.value for m in obj],
        ),
        default=BookingStatus.PENDING,
        nullable=False,
    )

    total_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)

    guest_special_requests: Mapped[str | None] = mapped_column(Text)
    contact_email: Mapped[str | None] = mapped_column(String(255))
    contact_phone: Mapped[str | None] = mapped_column(String(40))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), server_onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="bookings")
    room_type: Mapped[RoomType] = relationship(back_populates="bookings")
    payments: Mapped[list[Payment]] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan",
    )


class Payment(Base):
    """
    Test payment capture (simulated gateway). Never persist full PAN or CVV in plaintext — PCI DSS.
    We store BIN, last4, a display mask, expiry, and cardholder name for demo receipts / support.
    """

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="CASCADE"), index=True, nullable=False)

    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(
            PaymentStatus,
            name="payment_status_enum",
            values_callable=lambda obj: [m.value for m in obj],
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(40), default="test_simulator", nullable=False)

    # "PAN" for display / auditing: masked primary account number only (e.g. 424242******4242).
    pan_masked: Mapped[str] = mapped_column(String(32), nullable=False)
    pan_last_four: Mapped[str] = mapped_column(String(4), nullable=False)
    pan_bin: Mapped[str | None] = mapped_column(String(8), nullable=True)
    cardholder_name: Mapped[str] = mapped_column(String(120), nullable=False)
    exp_month: Mapped[int] = mapped_column(Integer, nullable=False)
    exp_year: Mapped[int] = mapped_column(Integer, nullable=False)

    failure_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    booking: Mapped[Booking] = relationship(back_populates="payments")


class MenuCategory(Base):
    __tablename__ = "menu_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    items: Mapped[list["MenuItem"]] = relationship(back_populates="category", cascade="all, delete-orphan")


class MenuItem(Base):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("menu_categories.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="EUR", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    category: Mapped[MenuCategory] = relationship(back_populates="items")


class SpaTreatment(Base):
    __tablename__ = "spa_treatments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="EUR", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    spa_bookings: Mapped[list["SpaBooking"]] = relationship(back_populates="treatment")


class RestaurantBooking(Base):
    __tablename__ = "restaurant_bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False)
    booking_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    booking_time: Mapped[time] = mapped_column(Time, nullable=False)
    party_size: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[BookingStatus] = mapped_column(
        Enum(
            BookingStatus,
            name="booking_status_enum",
            values_callable=lambda obj: [m.value for m in obj],
        ),
        default=BookingStatus.PENDING,
        nullable=False,
    )
    total_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[User] = relationship(back_populates="restaurant_bookings")
    lines: Mapped[list["RestaurantBookingLine"]] = relationship(
        back_populates="restaurant_booking",
        cascade="all, delete-orphan",
    )
    service_payments: Mapped[list["ServicePayment"]] = relationship(
        back_populates="restaurant_booking",
        cascade="all, delete-orphan",
    )


class RestaurantBookingLine(Base):
    __tablename__ = "restaurant_booking_lines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    restaurant_booking_id: Mapped[int] = mapped_column(
        ForeignKey("restaurant_bookings.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    menu_item_id: Mapped[int] = mapped_column(ForeignKey("menu_items.id", ondelete="RESTRICT"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    restaurant_booking: Mapped[RestaurantBooking] = relationship(back_populates="lines")
    menu_item: Mapped[MenuItem] = relationship()


class SpaBooking(Base):
    __tablename__ = "spa_bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False)
    treatment_id: Mapped[int] = mapped_column(ForeignKey("spa_treatments.id", ondelete="RESTRICT"), nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    status: Mapped[BookingStatus] = mapped_column(
        Enum(
            BookingStatus,
            name="booking_status_enum",
            values_callable=lambda obj: [m.value for m in obj],
        ),
        default=BookingStatus.PENDING,
        nullable=False,
    )
    total_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped[User] = relationship(back_populates="spa_bookings")
    treatment: Mapped[SpaTreatment] = relationship(back_populates="spa_bookings")
    service_payments: Mapped[list["ServicePayment"]] = relationship(
        back_populates="spa_booking",
        cascade="all, delete-orphan",
    )


class ServicePayment(Base):
    """Test card capture for restaurant or spa bookings (same rules as room Payment)."""

    __tablename__ = "service_payments"
    __table_args__ = (
        CheckConstraint(
            "(restaurant_booking_id IS NOT NULL AND spa_booking_id IS NULL) "
            "OR (restaurant_booking_id IS NULL AND spa_booking_id IS NOT NULL)",
            name="ck_service_payment_one_target",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    restaurant_booking_id: Mapped[int | None] = mapped_column(
        ForeignKey("restaurant_bookings.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    spa_booking_id: Mapped[int | None] = mapped_column(
        ForeignKey("spa_bookings.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )

    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(
            PaymentStatus,
            name="payment_status_enum",
            values_callable=lambda obj: [m.value for m in obj],
            native_enum=False,
            length=20,
        ),
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(40), default="test_simulator", nullable=False)
    pan_masked: Mapped[str] = mapped_column(String(32), nullable=False)
    pan_last_four: Mapped[str] = mapped_column(String(4), nullable=False)
    pan_bin: Mapped[str | None] = mapped_column(String(8), nullable=True)
    cardholder_name: Mapped[str] = mapped_column(String(120), nullable=False)
    exp_month: Mapped[int] = mapped_column(Integer, nullable=False)
    exp_year: Mapped[int] = mapped_column(Integer, nullable=False)
    failure_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    restaurant_booking: Mapped[RestaurantBooking | None] = relationship(back_populates="service_payments")
    spa_booking: Mapped[SpaBooking | None] = relationship(back_populates="service_payments")


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotels.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    score: Mapped[Decimal] = mapped_column(Numeric(3, 1), nullable=False)  # 1.0–10.0 like Booking
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    stay_month_label: Mapped[str | None] = mapped_column(String(40))  # e.g. "March 2025"

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    hotel: Mapped[Hotel] = relationship(back_populates="reviews")
    user: Mapped[User] = relationship(back_populates="reviews")

    __table_args__ = (UniqueConstraint("user_id", "hotel_id", name="uq_review_user_hotel"),)
