from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Hotel, RoomType
from app.models.enums import CancellationPolicy
from app.schemas.booking import AvailabilityOut, NightlyAvailability
from app.schemas.catalog import RoomCardOut, RoomDetailOut
from app.services.bookings_service import nightly_rows

router = APIRouter(prefix="/catalog", tags=["catalog"])


def _cancellation_label(policy: CancellationPolicy) -> str:
    match policy:
        case CancellationPolicy.FREE_CANCEL:
            return "Free cancellation on selected rates"
        case CancellationPolicy.MODERATE:
            return "Moderate — partial refund if you cancel in time"
        case CancellationPolicy.NON_REFUNDABLE:
            return "Non-refundable — lowest price, no refund after booking"
        case _:
            return str(policy.value)


def _images_for_room_type(rt: RoomType, hotel: Hotel) -> tuple[str, str]:
    rphotos = sorted(rt.photos, key=lambda p: p.sort_order)
    if len(rphotos) >= 2:
        return rphotos[0].url, rphotos[1].url
    if len(rphotos) == 1:
        u = rphotos[0].url
        return u, u
    hphotos = sorted(hotel.photos, key=lambda p: (not p.is_primary, p.sort_order))
    if hphotos:
        u = hphotos[0].url
        return u, u
    placeholder = "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&w=1200&q=80"
    return placeholder, placeholder


def _amenity_names(hotel: Hotel) -> list[str]:
    return [a.name for a in sorted(hotel.amenities, key=lambda x: (x.category, x.name))]


def _to_card(rt: RoomType, hotel: Hotel) -> RoomCardOut:
    img, img_lg = _images_for_room_type(rt, hotel)
    occ = rt.max_adults + rt.max_children
    return RoomCardOut(
        id=rt.id,
        hotel_slug=hotel.slug,
        hotel_name=hotel.name,
        name=rt.name,
        description=rt.description,
        size_sqm=rt.size_sqm,
        max_occupancy=occ,
        base_price_per_night=Decimal(rt.base_price_per_night),
        currency=rt.currency,
        image=img,
        image_lg=img_lg,
        amenity_names=_amenity_names(hotel),
    )


def _hotel_rules(hotel: Hotel, rt: RoomType) -> list[str]:
    pol = _cancellation_label(rt.cancellation_policy)
    rules = [
        f"Check-in from {hotel.check_in_from.strftime('%H:%M')}",
        f"Check-out until {hotel.check_out_until.strftime('%H:%M')}",
        pol,
        f"{hotel.address_line}, {hotel.city}",
    ]
    if rt.meal_plan_hint:
        rules.append(rt.meal_plan_hint)
    return rules


@router.get("/rooms", response_model=list[RoomCardOut])
def list_room_cards(
    db: Session = Depends(get_db),
    guests: int | None = Query(
        default=None,
        ge=1,
        le=20,
        description="Only room types that fit at least this many guests (adults + children).",
    ),
) -> list[RoomCardOut]:
    stmt = (
        select(RoomType)
        .join(Hotel, RoomType.hotel_id == Hotel.id)
        .options(
            selectinload(RoomType.photos),
            selectinload(RoomType.hotel).selectinload(Hotel.photos),
            selectinload(RoomType.hotel).selectinload(Hotel.amenities),
        )
        .order_by(Hotel.country, Hotel.city, Hotel.name, RoomType.base_price_per_night)
    )
    if guests is not None:
        stmt = stmt.where((RoomType.max_adults + RoomType.max_children) >= guests)
    rows = db.execute(stmt).scalars().unique().all()
    return [_to_card(rt, rt.hotel) for rt in rows]


@router.get("/rooms/{room_type_id}/availability", response_model=AvailabilityOut)
def room_type_availability(
    room_type_id: int,
    db: Session = Depends(get_db),
    date_from: date | None = Query(default=None, alias="from"),
    date_to: date | None = Query(default=None, alias="to"),
) -> AvailabilityOut:
    """Per-night sold vs total_units (each night is check_in <= night < check_out for existing stays)."""
    rt = db.get(RoomType, room_type_id)
    if rt is None:
        raise HTTPException(status_code=404, detail="Room type not found")
    today = date.today()
    df = date_from or today
    dt = date_to or (df + timedelta(days=370))
    if df >= dt:
        raise HTTPException(status_code=400, detail="Query `to` must be after `from`")
    rows = nightly_rows(db, room_type_id, df, dt)
    nightly = [
        NightlyAvailability(date=d, sold_units=sold, total_units=tot, available_units=tot - sold)
        for d, sold, tot in rows
    ]
    return AvailabilityOut(room_type_id=room_type_id, nightly=nightly)


@router.get("/rooms/{room_type_id}", response_model=RoomDetailOut)
def get_room_card_detail(room_type_id: int, db: Session = Depends(get_db)) -> RoomDetailOut:
    stmt = (
        select(RoomType)
        .where(RoomType.id == room_type_id)
        .options(
            selectinload(RoomType.photos),
            selectinload(RoomType.hotel).selectinload(Hotel.photos),
            selectinload(RoomType.hotel).selectinload(Hotel.amenities),
        )
    )
    rt = db.execute(stmt).scalar_one_or_none()
    if rt is None:
        raise HTTPException(status_code=404, detail="Room type not found")
    hotel = rt.hotel
    card = _to_card(rt, hotel)
    return RoomDetailOut(
        **card.model_dump(),
        tagline=hotel.tagline,
        hotel_description=hotel.description,
        address_line=hotel.address_line,
        city=hotel.city,
        country=hotel.country,
        check_in_from=hotel.check_in_from.strftime("%H:%M"),
        check_out_until=hotel.check_out_until.strftime("%H:%M"),
        cancellation_policy=rt.cancellation_policy.value,
        cancellation_label=_cancellation_label(rt.cancellation_policy),
        meal_plan_hint=rt.meal_plan_hint,
        hotel_rules=_hotel_rules(hotel, rt),
    )
