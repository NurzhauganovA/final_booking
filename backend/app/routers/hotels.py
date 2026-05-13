from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Hotel, Review, RoomType
from app.schemas.hotel import AmenityOut, HotelDetail, HotelPhotoOut, HotelSummary, ReviewOut, RoomTypeOut

router = APIRouter(prefix="/hotels", tags=["hotels"])


def _primary_photo_url(hotel: Hotel) -> str | None:
    primary = next((p for p in hotel.photos if p.is_primary), None)
    if primary:
        return primary.url
    return hotel.photos[0].url if hotel.photos else None


def _from_price(hotel: Hotel) -> Decimal | None:
    if not hotel.room_types:
        return None
    return min(rt.base_price_per_night for rt in hotel.room_types)


def _to_summary(hotel: Hotel) -> HotelSummary:
    return HotelSummary(
        id=hotel.id,
        name=hotel.name,
        slug=hotel.slug,
        property_type=hotel.property_type.value,
        city=hotel.city,
        country=hotel.country,
        tagline=hotel.tagline,
        review_score=hotel.review_score,
        review_count=hotel.review_count,
        default_currency=hotel.default_currency,
        primary_photo_url=_primary_photo_url(hotel),
        from_price_per_night=_from_price(hotel),
    )


def _time_str(t) -> str:
    return t.strftime("%H:%M")


@router.get("", response_model=list[HotelSummary])
def list_hotels(
    db: Session = Depends(get_db),
    city: str | None = Query(default=None, description="Case-insensitive partial match"),
    country: str | None = Query(default=None),
    q: str | None = Query(default=None, description="Search name or tagline"),
) -> list[HotelSummary]:
    stmt = (
        select(Hotel)
        .options(
            selectinload(Hotel.photos),
            selectinload(Hotel.room_types),
        )
        .order_by(Hotel.country, Hotel.city, Hotel.name)
    )
    if city:
        stmt = stmt.where(Hotel.city.ilike(f"%{city.strip()}%"))
    if country:
        stmt = stmt.where(Hotel.country.ilike(f"%{country.strip()}%"))
    if q:
        term = f"%{q.strip()}%"
        stmt = stmt.where(or_(Hotel.name.ilike(term), Hotel.tagline.ilike(term)))
    rows = db.execute(stmt).scalars().unique().all()
    return [_to_summary(h) for h in rows]


@router.get("/{slug}", response_model=HotelDetail)
def get_hotel(slug: str, db: Session = Depends(get_db)) -> HotelDetail:
    stmt = (
        select(Hotel)
        .where(Hotel.slug == slug)
        .options(
            selectinload(Hotel.photos),
            selectinload(Hotel.amenities),
            selectinload(Hotel.room_types).selectinload(RoomType.photos),
            selectinload(Hotel.reviews).selectinload(Review.user),
        )
    )
    hotel = db.execute(stmt).scalar_one_or_none()
    if hotel is None:
        raise HTTPException(status_code=404, detail="Hotel not found")

    reviews_sorted = sorted(hotel.reviews, key=lambda r: r.created_at, reverse=True)
    review_out = [
        ReviewOut(
            score=r.score,
            title=r.title,
            body=r.body,
            stay_month_label=r.stay_month_label,
            author_name=r.user.full_name,
        )
        for r in reviews_sorted[:25]
    ]

    photos_out = [
        HotelPhotoOut.model_validate(p, from_attributes=True)
        for p in sorted(hotel.photos, key=lambda p: p.sort_order)
    ]
    amenities_out = [
        AmenityOut.model_validate(a, from_attributes=True)
        for a in sorted(hotel.amenities, key=lambda a: (a.category, a.name))
    ]
    room_types_sorted = sorted(hotel.room_types, key=lambda rt: rt.base_price_per_night)
    room_types_out = [RoomTypeOut.model_validate(rt, from_attributes=True) for rt in room_types_sorted]

    base = _to_summary(hotel)
    return HotelDetail(
        **base.model_dump(),
        star_rating=hotel.star_rating,
        address_line=hotel.address_line,
        region=hotel.region,
        postal_code=hotel.postal_code,
        latitude=hotel.latitude,
        longitude=hotel.longitude,
        description=hotel.description,
        check_in_from=_time_str(hotel.check_in_from),
        check_out_until=_time_str(hotel.check_out_until),
        phone_public=hotel.phone_public,
        email_public=hotel.email_public,
        photos=photos_out,
        amenities=amenities_out,
        room_types=room_types_out,
        reviews=review_out,
    )
