"""Booking inventory, pricing, and availability helpers."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Booking, RoomType
from app.models.enums import BookingStatus

ACTIVE_BOOKING_STATUSES: tuple[BookingStatus, ...] = (BookingStatus.CONFIRMED, BookingStatus.PENDING)


def sold_units_on_night(db: Session, room_type_id: int, night: date) -> int:
    q = select(func.coalesce(func.sum(Booking.num_rooms), 0)).where(
        Booking.room_type_id == room_type_id,
        Booking.status.in_(ACTIVE_BOOKING_STATUSES),
        Booking.check_in <= night,
        Booking.check_out > night,
    )
    return int(db.execute(q).scalar_one())


def nightly_rows(db: Session, room_type_id: int, date_from: date, date_to: date) -> list[tuple[date, int, int]]:
    """For each night in [date_from, date_to), return (night, sold, total_units). date_to exclusive."""
    rt = db.execute(select(RoomType).where(RoomType.id == room_type_id)).scalar_one_or_none()
    if rt is None:
        return []
    total = rt.total_units
    rows: list[tuple[date, int, int]] = []
    d = date_from
    while d < date_to:
        rows.append((d, sold_units_on_night(db, room_type_id, d), total))
        d += timedelta(days=1)
    return rows


def validate_booking_window(
    db: Session,
    rt: RoomType,
    check_in: date,
    check_out: date,
    num_rooms: int,
) -> tuple[bool, str]:
    if check_in >= check_out:
        return False, "check_out must be after check_in"
    if num_rooms < 1 or num_rooms > rt.total_units:
        return False, "invalid num_rooms for this room type"
    d = check_in
    while d < check_out:
        if sold_units_on_night(db, rt.id, d) + num_rooms > rt.total_units:
            return False, f"Not enough rooms on {d.isoformat()}"
        d += timedelta(days=1)
    return True, ""


def compute_stay_total(rt: RoomType, check_in: date, check_out: date, num_rooms: int) -> Decimal:
    nights = (check_out - check_in).days
    if nights < 1:
        return Decimal("0")
    per = Decimal(rt.base_price_per_night)
    return per * Decimal(nights * num_rooms)


def validate_guest_counts(rt: RoomType, num_rooms: int, adults: int, children: int) -> tuple[bool, str]:
    max_a = rt.max_adults * num_rooms
    max_c = rt.max_children * num_rooms
    if adults < 1:
        return False, "at least one adult required"
    if adults > max_a:
        return False, f"too many adults for this room (max {max_a} for {num_rooms} room(s))"
    if children > max_c:
        return False, f"too many children for this room (max {max_c} for {num_rooms} room(s))"
    return True, ""
