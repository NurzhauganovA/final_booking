"""Spa treatments and prepaid bookings."""

from __future__ import annotations

from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.deps import get_current_user
from app.models import ServicePayment, SpaBooking, SpaTreatment, User
from app.models.enums import BookingStatus, PaymentStatus
from app.schemas.experiences import (
    ServiceCheckoutOut,
    ServicePaymentOut,
    SpaBookingCreate,
    SpaBookingOut,
    SpaTreatmentOut,
)
from app.schemas.payment import TestPaymentIn
from app.services.payment_service import (
    normalize_card_number,
    parse_and_mask_pan,
    simulate_gateway_decision,
)

router = APIRouter(prefix="/spa", tags=["spa"])


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _sb_out(b: SpaBooking) -> SpaBookingOut:
    return SpaBookingOut(
        id=b.id,
        treatment_name=b.treatment.name,
        duration_minutes=b.treatment.duration_minutes,
        start_at=b.start_at,
        status=b.status.value,
        total_price=b.total_price,
        currency=b.currency,
        notes=b.notes,
        created_at=b.created_at,
    )


@router.get("/treatments", response_model=list[SpaTreatmentOut])
def list_treatments(db: Session = Depends(get_db)) -> list[SpaTreatmentOut]:
    rows = db.execute(select(SpaTreatment).where(SpaTreatment.is_active.is_(True)).order_by(SpaTreatment.id)).scalars().all()
    return [SpaTreatmentOut.model_validate(t) for t in rows]


@router.post("/bookings", response_model=SpaBookingOut, status_code=status.HTTP_201_CREATED)
def create_spa_booking(
    payload: SpaBookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SpaBookingOut:
    tr = db.get(SpaTreatment, payload.treatment_id)
    if tr is None or not tr.is_active:
        raise HTTPException(status_code=404, detail="Treatment not found")

    start = _utc(payload.start_at)
    if start <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="start_at must be in the future")

    sb = SpaBooking(
        user_id=user.id,
        treatment_id=tr.id,
        start_at=start,
        status=BookingStatus.PENDING,
        total_price=tr.price,
        currency=tr.currency,
        notes=payload.notes,
    )
    db.add(sb)
    db.commit()
    db.refresh(sb)
    full = db.execute(
        select(SpaBooking).where(SpaBooking.id == sb.id).options(selectinload(SpaBooking.treatment))
    ).scalar_one()
    return _sb_out(full)


@router.get("/bookings/me", response_model=list[SpaBookingOut])
def list_my_spa_bookings(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[SpaBookingOut]:
    stmt = (
        select(SpaBooking)
        .where(SpaBooking.user_id == user.id)
        .options(selectinload(SpaBooking.treatment))
        .order_by(SpaBooking.created_at.desc().nullslast(), SpaBooking.id.desc())
    )
    rows = db.execute(stmt).scalars().all()
    return [_sb_out(b) for b in rows]


@router.get("/bookings/{booking_id}/payment", response_model=ServiceCheckoutOut)
def spa_checkout_info(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ServiceCheckoutOut:
    b = db.execute(
        select(SpaBooking)
        .where(SpaBooking.id == booking_id, SpaBooking.user_id == user.id)
        .options(selectinload(SpaBooking.treatment))
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    sub = f"{b.treatment.name} · {b.treatment.duration_minutes} min · {b.start_at.isoformat()}"
    return ServiceCheckoutOut(
        kind="spa",
        booking_id=b.id,
        status=b.status.value,
        amount=b.total_price,
        currency=b.currency,
        title="Spa treatment",
        subtitle=sub,
    )


@router.post("/bookings/{booking_id}/payment/test", response_model=ServicePaymentOut)
def pay_spa_booking(
    booking_id: int,
    payload: TestPaymentIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ServicePaymentOut:
    b = db.execute(
        select(SpaBooking).where(SpaBooking.id == booking_id, SpaBooking.user_id == user.id).with_for_update()
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.status == BookingStatus.CONFIRMED:
        raise HTTPException(status_code=400, detail="Already paid")
    if b.status != BookingStatus.PENDING:
        raise HTTPException(status_code=400, detail="This booking cannot be paid")

    existing_ok = db.execute(
        select(ServicePayment).where(
            ServicePayment.spa_booking_id == b.id,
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
            restaurant_booking_id=None,
            spa_booking_id=b.id,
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
        restaurant_booking_id=None,
        spa_booking_id=b.id,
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


@router.post("/bookings/{booking_id}/cancel", response_model=SpaBookingOut)
def cancel_spa_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SpaBookingOut:
    b = db.execute(
        select(SpaBooking)
        .where(SpaBooking.id == booking_id, SpaBooking.user_id == user.id)
        .options(selectinload(SpaBooking.treatment))
    ).scalar_one_or_none()
    if b is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.status not in (BookingStatus.PENDING, BookingStatus.CONFIRMED):
        raise HTTPException(status_code=400, detail="Cannot cancel this booking")
    b.status = BookingStatus.CANCELLED_BY_GUEST
    db.commit()
    return _sb_out(b)
