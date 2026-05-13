"""Restaurant menu and prepaid table bookings."""

from __future__ import annotations

from datetime import date, time as time_type
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user
from app.models import (
    MenuCategory,
    MenuItem,
    RestaurantBooking,
    RestaurantBookingLine,
    ServicePayment,
    User,
)
from app.models.enums import BookingStatus, PaymentStatus
from app.schemas.experiences import (
    MenuCategoryOut,
    MenuItemOut,
    RestaurantBookingCreate,
    RestaurantBookingOut,
    RestaurantLineOut,
    ServiceCheckoutOut,
    ServicePaymentOut,
)
from app.schemas.payment import TestPaymentIn
from app.services.payment_service import (
    normalize_card_number,
    parse_and_mask_pan,
    simulate_gateway_decision,
)

router = APIRouter(prefix="/restaurant", tags=["restaurant"])


def _parse_hhmm(s: str) -> time_type:
    parts = s.strip().split(":")
    if len(parts) != 2:
        raise ValueError("Invalid time")
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError("Invalid time")
    return time_type(h, m)


def _time_str(t: time_type) -> str:
    return t.strftime("%H:%M")


def _rb_out(b: RestaurantBooking) -> RestaurantBookingOut:
    lines = [
        RestaurantLineOut(
            menu_item_name=ln.menu_item.name,
            quantity=ln.quantity,
            unit_price=ln.unit_price,
            line_total=ln.line_total,
        )
        for ln in b.lines
    ]
    return RestaurantBookingOut(
        id=b.id,
        booking_date=b.booking_date,
        booking_time=_time_str(b.booking_time),
        party_size=b.party_size,
        status=b.status.value,
        total_price=b.total_price,
        currency=b.currency,
        notes=b.notes,
        lines=lines,
        created_at=b.created_at,
    )


@router.get("/menu", response_model=list[MenuCategoryOut])
def get_menu(db: Session = Depends(get_db)) -> list[MenuCategoryOut]:
    stmt = (
        select(MenuCategory)
        .options(selectinload(MenuCategory.items))
        .order_by(MenuCategory.sort_order, MenuCategory.id)
    )
    cats = db.execute(stmt).scalars().all()
    out: list[MenuCategoryOut] = []
    for c in cats:
        items = [i for i in c.items if i.is_active]
        items.sort(key=lambda x: (x.sort_order, x.id))
        out.append(
            MenuCategoryOut(
                id=c.id,
                name=c.name,
                sort_order=c.sort_order,
                items=[MenuItemOut.model_validate(i) for i in items],
            )
        )
    return out


@router.post("/bookings", response_model=RestaurantBookingOut, status_code=status.HTTP_201_CREATED)
def create_restaurant_booking(
    payload: RestaurantBookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RestaurantBookingOut:
    today = date.today()
    if payload.booking_date < today:
        raise HTTPException(status_code=400, detail="booking_date cannot be in the past")
    try:
        t = _parse_hhmm(payload.booking_time)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid booking_time (use HH:MM)") from exc

    item_ids = [ln.menu_item_id for ln in payload.lines]
    items = db.execute(select(MenuItem).where(MenuItem.id.in_(item_ids))).scalars().all()
    by_id = {i.id: i for i in items}
    if len(by_id) != len(set(item_ids)):
        raise HTTPException(status_code=400, detail="Unknown menu_item_id")

    total = Decimal("0")
    currency: str | None = None
    for ln in payload.lines:
        mi = by_id[ln.menu_item_id]
        if not mi.is_active:
            raise HTTPException(status_code=400, detail=f"Menu item {mi.id} is not available")
        if currency is None:
            currency = mi.currency
        elif mi.currency != currency:
            raise HTTPException(status_code=400, detail="Mixed currencies in one order are not supported")
        total += mi.price * Decimal(ln.quantity)
    assert currency is not None

    rb = RestaurantBooking(
        user_id=user.id,
        booking_date=payload.booking_date,
        booking_time=t,
        party_size=payload.party_size,
        status=BookingStatus.PENDING,
        total_price=total,
        currency=currency,
        notes=payload.notes,
    )
    db.add(rb)
    db.flush()

    for ln in payload.lines:
        mi = by_id[ln.menu_item_id]
        lt = mi.price * Decimal(ln.quantity)
        db.add(
            RestaurantBookingLine(
                restaurant_booking_id=rb.id,
                menu_item_id=mi.id,
                quantity=ln.quantity,
                unit_price=mi.price,
                line_total=lt,
            )
        )
    db.commit()
    full = db.execute(
        select(RestaurantBooking)
        .where(RestaurantBooking.id == rb.id)
        .options(selectinload(RestaurantBooking.lines).selectinload(RestaurantBookingLine.menu_item))
    ).scalar_one()
    return _rb_out(full)


@router.get("/bookings/me", response_model=list[RestaurantBookingOut])
def list_my_restaurant_bookings(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[RestaurantBookingOut]:
    stmt = (
        select(RestaurantBooking)
        .where(RestaurantBooking.user_id == user.id)
        .options(selectinload(RestaurantBooking.lines).selectinload(RestaurantBookingLine.menu_item))
        .order_by(RestaurantBooking.created_at.desc().nullslast(), RestaurantBooking.id.desc())
    )
    rows = db.execute(stmt).scalars().all()
    return [_rb_out(b) for b in rows]


@router.get("/bookings/{booking_id}/payment", response_model=ServiceCheckoutOut)
def restaurant_checkout_info(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ServiceCheckoutOut:
    b = db.execute(
        select(RestaurantBooking)
        .where(RestaurantBooking.id == booking_id, RestaurantBooking.user_id == user.id)
        .options(selectinload(RestaurantBooking.lines).selectinload(RestaurantBookingLine.menu_item))
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    sub = f"{b.booking_date.isoformat()} at {_time_str(b.booking_time)} · {b.party_size} guests · pre-order"
    return ServiceCheckoutOut(
        kind="restaurant",
        booking_id=b.id,
        status=b.status.value,
        amount=b.total_price,
        currency=b.currency,
        title="Restaurant reservation",
        subtitle=sub,
    )


@router.post("/bookings/{booking_id}/payment/test", response_model=ServicePaymentOut)
def pay_restaurant_booking(
    booking_id: int,
    payload: TestPaymentIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ServicePaymentOut:
    b = db.execute(
        select(RestaurantBooking)
        .where(RestaurantBooking.id == booking_id, RestaurantBooking.user_id == user.id)
        .with_for_update()
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.status == BookingStatus.CONFIRMED:
        raise HTTPException(status_code=400, detail="Already paid")
    if b.status != BookingStatus.PENDING:
        raise HTTPException(status_code=400, detail="This reservation cannot be paid")

    existing_ok = db.execute(
        select(ServicePayment).where(
            ServicePayment.restaurant_booking_id == b.id,
            ServicePayment.status == PaymentStatus.SUCCEEDED,
        )
    ).scalar_one_or_none()
    if existing_ok is not None:
        raise HTTPException(status_code=400, detail="Payment already recorded")

    today = date.today()
    if payload.exp_year < today.year or (payload.exp_year == today.year and payload.exp_month < today.month):
        raise HTTPException(status_code=400, detail="Card has expired")

    digits = normalize_card_number(payload.card_number)
    if len(digits) < 12:
        raise HTTPException(status_code=400, detail="Invalid card number")
    try:
        parsed = parse_and_mask_pan(digits)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    ok, fail_reason = simulate_gateway_decision(digits)
    if not ok:
        sp = ServicePayment(
            restaurant_booking_id=b.id,
            spa_booking_id=None,
            amount=b.total_price,
            currency=b.currency,
            status=PaymentStatus.FAILED,
            provider="test_simulator",
            pan_masked=parsed.pan_masked,
            pan_last_four=parsed.pan_last_four,
            pan_bin=parsed.pan_bin,
            cardholder_name=payload.cardholder_name,
            exp_month=payload.exp_month,
            exp_year=payload.exp_year,
            failure_reason=fail_reason,
        )
        db.add(sp)
        db.commit()
        db.refresh(sp)
        raise HTTPException(status_code=400, detail=fail_reason or "payment_failed")

    sp = ServicePayment(
        restaurant_booking_id=b.id,
        spa_booking_id=None,
        amount=b.total_price,
        currency=b.currency,
        status=PaymentStatus.SUCCEEDED,
        provider="test_simulator",
        pan_masked=parsed.pan_masked,
        pan_last_four=parsed.pan_last_four,
        pan_bin=parsed.pan_bin,
        cardholder_name=payload.cardholder_name,
        exp_month=payload.exp_month,
        exp_year=payload.exp_year,
        failure_reason=None,
    )
    db.add(sp)
    b.status = BookingStatus.CONFIRMED
    db.commit()
    db.refresh(sp)
    return ServicePaymentOut.model_validate(sp)


@router.post("/bookings/{booking_id}/cancel", response_model=RestaurantBookingOut)
def cancel_restaurant_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RestaurantBookingOut:
    b = db.execute(
        select(RestaurantBooking)
        .where(RestaurantBooking.id == booking_id, RestaurantBooking.user_id == user.id)
        .options(selectinload(RestaurantBooking.lines).selectinload(RestaurantBookingLine.menu_item))
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.status not in (BookingStatus.PENDING, BookingStatus.CONFIRMED):
        raise HTTPException(status_code=400, detail="Cannot cancel this reservation")
    b.status = BookingStatus.CANCELLED_BY_GUEST
    db.commit()
    return _rb_out(b)
