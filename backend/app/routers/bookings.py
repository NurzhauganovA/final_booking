from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user
from app.models import Booking, Payment, RoomType, User
from app.models.enums import BookingStatus, PaymentStatus
from app.schemas.booking import BookingCreate, BookingOut
from app.schemas.payment import CheckoutInfoOut, PaymentOut, TestPaymentIn
from app.services.bookings_service import (
    compute_stay_total,
    validate_booking_window,
    validate_guest_counts,
)
from app.services.payment_service import (
    normalize_card_number,
    parse_and_mask_pan,
    simulate_gateway_decision,
)

router = APIRouter(prefix="/bookings", tags=["bookings"])


def _booking_out(b: Booking) -> BookingOut:
    rt = b.room_type
    hotel = rt.hotel
    return BookingOut(
        id=b.id,
        room_type_id=b.room_type_id,
        room_type_name=rt.name,
        hotel_name=hotel.name,
        check_in=b.check_in,
        check_out=b.check_out,
        num_rooms=b.num_rooms,
        adults=b.adults,
        children=b.children,
        status=b.status.value,
        total_price=b.total_price,
        currency=b.currency,
        guest_special_requests=b.guest_special_requests,
        contact_email=b.contact_email,
        contact_phone=b.contact_phone,
        created_at=b.created_at,
    )


def _load_booking(db: Session, booking_id: int, user_id: int) -> Booking | None:
    return db.execute(
        select(Booking)
        .where(Booking.id == booking_id, Booking.user_id == user_id)
        .options(selectinload(Booking.room_type).selectinload(RoomType.hotel))
    ).scalar_one_or_none()


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> BookingOut:
    rt = db.execute(
        select(RoomType).where(RoomType.id == payload.room_type_id).with_for_update()
    ).scalar_one_or_none()
    if rt is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room type not found")

    today = date.today()
    if payload.check_in < today:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="check_in cannot be in the past")

    ok, err = validate_guest_counts(rt, payload.num_rooms, payload.adults, payload.children)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err)

    ok, err = validate_booking_window(db, rt, payload.check_in, payload.check_out, payload.num_rooms)
    if not ok:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=err)

    total = compute_stay_total(rt, payload.check_in, payload.check_out, payload.num_rooms)

    booking = Booking(
        user_id=user.id,
        room_type_id=rt.id,
        check_in=payload.check_in,
        check_out=payload.check_out,
        num_rooms=payload.num_rooms,
        adults=payload.adults,
        children=payload.children,
        status=BookingStatus.PENDING,
        total_price=total,
        currency=rt.currency,
        guest_special_requests=payload.guest_special_requests,
        contact_email=(payload.contact_email or user.email),
        contact_phone=(payload.contact_phone or user.phone),
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    full = _load_booking(db, booking.id, user.id)
    assert full is not None
    return _booking_out(full)


@router.get("/me", response_model=list[BookingOut])
def list_my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[BookingOut]:
    stmt = (
        select(Booking)
        .where(Booking.user_id == user.id)
        .options(selectinload(Booking.room_type).selectinload(RoomType.hotel))
        .order_by(Booking.created_at.desc().nullslast(), Booking.id.desc())
    )
    rows = db.execute(stmt).scalars().all()
    return [_booking_out(b) for b in rows]


@router.get("/{booking_id}/payment", response_model=CheckoutInfoOut)
def checkout_info(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CheckoutInfoOut:
    b = _load_booking(db, booking_id, user.id)
    if b is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    rt = b.room_type
    hotel = rt.hotel
    return CheckoutInfoOut(
        booking_id=b.id,
        status=b.status.value,
        amount=b.total_price,
        currency=b.currency,
        room_type_name=rt.name,
        hotel_name=hotel.name,
        check_in=b.check_in,
        check_out=b.check_out,
    )


@router.post("/{booking_id}/payment/test", response_model=PaymentOut)
def pay_with_test_card(
    booking_id: int,
    payload: TestPaymentIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> PaymentOut:
    b = db.execute(
        select(Booking)
        .where(Booking.id == booking_id, Booking.user_id == user.id)
        .options(selectinload(Booking.room_type))
        .with_for_update()
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    if b.status == BookingStatus.CONFIRMED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Booking is already paid")

    if b.status != BookingStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This booking cannot be paid (cancelled or completed)",
        )

    existing_ok = db.execute(
        select(Payment).where(Payment.booking_id == b.id, Payment.status == PaymentStatus.SUCCEEDED)
    ).scalar_one_or_none()
    if existing_ok is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment already recorded")

    today = date.today()
    if payload.exp_year < today.year or (
        payload.exp_year == today.year and payload.exp_month < today.month
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Card has expired")

    digits = normalize_card_number(payload.card_number)
    if len(digits) < 12:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid card number")

    try:
        parsed = parse_and_mask_pan(digits)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    ok, fail_reason = simulate_gateway_decision(digits)
    if not ok:
        fail_pay = Payment(
            booking_id=b.id,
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
        db.add(fail_pay)
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=fail_reason or "payment_failed")

    pay = Payment(
        booking_id=b.id,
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
    db.add(pay)
    b.status = BookingStatus.CONFIRMED
    db.commit()
    db.refresh(pay)
    return PaymentOut.model_validate(pay)


@router.get("/{booking_id}", response_model=BookingOut)
def get_booking(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> BookingOut:
    b = _load_booking(db, booking_id, user.id)
    if b is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return _booking_out(b)


@router.post("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> BookingOut:
    b = db.execute(select(Booking).where(Booking.id == booking_id, Booking.user_id == user.id)).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    if b.status not in (BookingStatus.CONFIRMED, BookingStatus.PENDING):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This booking cannot be cancelled")
    b.status = BookingStatus.CANCELLED_BY_GUEST
    db.commit()
    full = _load_booking(db, booking_id, user.id)
    assert full is not None
    return _booking_out(full)
