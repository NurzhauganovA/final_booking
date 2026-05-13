"""
Idempotent seed: amenities, demo users, hotels (photos, room types, reviews).
Run: `python -m app.seeds.seed` from `backend/` with DATABASE_URL set.
"""

from __future__ import annotations

import logging
from datetime import date, time
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database import SessionLocal
from app.models import (
    Amenity,
    Booking,
    BookingStatus,
    CancellationPolicy,
    Hotel,
    HotelPhoto,
    MenuCategory,
    MenuItem,
    PropertyType,
    Review,
    RoomType,
    RoomTypePhoto,
    SpaTreatment,
    User,
)

log = logging.getLogger(__name__)

# Curated Unsplash URLs (stable paths) — property & room photography.
U = {
    "facade_modern": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1600&q=80",
    "lobby_marble": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1600&q=80",
    "pool_rooftop": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1600&q=80",
    "room_king": "https://images.unsplash.com/photo-1611892440504-42a792e54d32?auto=format&fit=crop&w=1600&q=80",
    "room_twin": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1600&q=80",
    "suite_living": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1600&q=80",
    "bathroom": "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1600&q=80",
    "courtyard": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=1600&q=80",
    "breakfast": "https://images.unsplash.com/photo-1559339352-11d035aa65de?auto=format&fit=crop&w=1600&q=80",
    "spa": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&w=1600&q=80",
    "historic": "https://images.unsplash.com/photo-1501117716987-c8e1ecb210cc?auto=format&fit=crop&w=1600&q=80",
    "apartment_window": "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?auto=format&fit=crop&w=1600&q=80",
    "hostel_bunk": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=1600&q=80",
    "garden": "https://images.unsplash.com/photo-1416879595882-3373a0480a5f?auto=format&fit=crop&w=1600&q=80",
}


def _amenity_specs() -> list[tuple[str, str, str]]:
    return [
        ("wifi", "Wi‑Fi", "internet"),
        ("parking", "Parking", "transport"),
        ("pool", "Swimming pool", "wellness"),
        ("spa", "Spa and wellness centre", "wellness"),
        ("gym", "Fitness centre", "wellness"),
        ("aircon", "Air conditioning", "room"),
        ("restaurant", "Restaurant", "food"),
        ("bar", "Bar", "food"),
        ("breakfast", "Breakfast available", "food"),
        ("24front", "24-hour front desk", "service"),
        ("concierge", "Concierge service", "service"),
        ("laundry", "Laundry", "service"),
        ("family", "Family rooms", "room"),
        ("nosmoke", "Non-smoking rooms", "room"),
        ("evcharge", "EV charging station", "transport"),
        ("airport_shuttle", "Airport shuttle", "transport"),
        ("terrace", "Sun terrace", "outdoors"),
        ("garden", "Garden", "outdoors"),
        ("meeting", "Meeting rooms", "business"),
        ("pets", "Pets allowed", "policy"),
        ("kitchenette", "Kitchenette", "room"),
    ]


def seed_amenities(db: Session) -> dict[str, Amenity]:
    out: dict[str, Amenity] = {}
    for code, name, cat in _amenity_specs():
        row = db.execute(select(Amenity).where(Amenity.code == code)).scalar_one_or_none()
        if row is None:
            row = Amenity(code=code, name=name, category=cat)
            db.add(row)
            db.flush()
        out[code] = row
    return out


def seed_users(db: Session) -> dict[str, User]:
    specs = [
        ("demo@guest.test", "Demo Guest", "+998 90 000 00 01"),
        ("polina.k@example.com", "Polina Karimova", "+998 91 111 22 33"),
        ("alex.meyer@example.com", "Alex Meyer", "+49 30 2222 3333"),
    ]
    pwd = hash_password("demo12345")
    out: dict[str, User] = {}
    for email, name, phone in specs:
        row = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if row is None:
            row = User(email=email, password_hash=pwd, full_name=name, phone=phone)
            db.add(row)
            db.flush()
        out[email] = row
    return out


def seed_restaurant_spa(db: Session) -> None:
    """Idempotent: menu + spa catalog for restaurant/spa APIs."""
    if db.execute(select(MenuCategory).limit(1)).scalar_one_or_none() is not None:
        return

    c0 = MenuCategory(name="Small plates & starters", sort_order=0)
    c1 = MenuCategory(name="Mains", sort_order=1)
    c2 = MenuCategory(name="Desserts", sort_order=2)
    c3 = MenuCategory(name="Wine & bar", sort_order=3)
    db.add_all([c0, c1, c2, c3])
    db.flush()

    def mi(cat_id: int, name: str, desc: str, price: str, so: int) -> MenuItem:
        return MenuItem(
            category_id=cat_id,
            name=name,
            description=desc,
            price=Decimal(price),
            currency="EUR",
            sort_order=so,
            is_active=True,
        )

    db.add_all(
        [
            mi(c0.id, "Beetroot hummus", "Sesame, herbs, warm flatbread.", "9.50", 0),
            mi(c0.id, "Cured trout", "Dill cream, pickled cucumber, rye crumbs.", "14.00", 1),
            mi(c0.id, "Burrata", "Roasted tomatoes, basil oil, aged balsamic.", "13.50", 2),
            mi(c1.id, "Herb-roasted chicken", "Jus, seasonal vegetables, potato fondant.", "26.00", 0),
            mi(c1.id, "Risotto ai funghi", "Carnaroli rice, porcini, parmesan.", "22.00", 1),
            mi(c1.id, "Grilled sea bass", "Fennel salad, citrus butter.", "28.50", 2),
            mi(c2.id, "Chocolate fondant", "Vanilla créme anglaise.", "10.00", 0),
            mi(c2.id, "Panna cotta", "Passion fruit, mint.", "9.00", 1),
            mi(c3.id, "Sommelier flight (3 glasses)", "Curated pairing — ask server.", "24.00", 0),
        ]
    )

    db.add_all(
        [
            SpaTreatment(
                name="Aromatherapy massage — 60 min",
                description="Swedish flow with essential oils of your choice.",
                duration_minutes=60,
                price=Decimal("85.00"),
                currency="EUR",
                is_active=True,
            ),
            SpaTreatment(
                name="Deep tissue — 45 min",
                description="Focused work on shoulders, back, and legs.",
                duration_minutes=45,
                price=Decimal("72.00"),
                currency="EUR",
                is_active=True,
            ),
            SpaTreatment(
                name="Hydrating facial — 50 min",
                description="Cleanse, mask, massage, SPF finish.",
                duration_minutes=50,
                price=Decimal("68.00"),
                currency="EUR",
                is_active=True,
            ),
            SpaTreatment(
                name="Couples ritual — 90 min",
                description="Side-by-side massage and mini facial.",
                duration_minutes=90,
                price=Decimal("195.00"),
                currency="EUR",
                is_active=True,
            ),
        ]
    )


def _attach_amenities(hotel: Hotel, codes: list[str], by_code: dict[str, Amenity]) -> None:
    hotel.amenities = [by_code[c] for c in codes if c in by_code]


def seed_hotels(db: Session, amenities: dict[str, Amenity], users: dict[str, User]) -> None:
    if db.execute(select(Hotel).limit(1)).scalar_one_or_none() is not None:
        log.info("Hotels already present — skipping property seed.")
        return

    # --- 1. International-style business hotel (Tashkent) ---
    h1 = Hotel(
        name="International Business Hotel Tashkent",
        slug="international-business-hotel-tashkent",
        property_type=PropertyType.HOTEL,
        star_rating=Decimal("4.5"),
        review_score=Decimal("8.9"),
        review_count=1842,
        address_line="9 Islam Karimov Street",
        city="Tashkent",
        region="Tashkent Region",
        country="Uzbekistan",
        postal_code="100047",
        latitude=Decimal("41.299500"),
        longitude=Decimal("69.240100"),
        tagline="Skyline views, airport shuttle, and a quiet executive floor.",
        description=(
            "Located between the international airport and the city centre, this hotel targets "
            "business travellers with spacious rooms, a 24-hour business centre, and multiple "
            "dining options. Guests praise the breakfast buffet and the attentive housekeeping team."
        ),
        check_in_from=time(14, 0),
        check_out_until=time(12, 0),
        default_currency="USD",
        phone_public="+998 71 120 45 67",
        email_public="reservations@ibht.example.com",
    )
    _attach_amenities(
        h1,
        ["wifi", "parking", "pool", "gym", "aircon", "restaurant", "bar", "breakfast", "24front", "concierge", "laundry", "meeting", "airport_shuttle", "nosmoke"],
        amenities,
    )
    h1.photos = [
        HotelPhoto(url=U["facade_modern"], alt_text="Hotel exterior at dusk", sort_order=0, is_primary=True),
        HotelPhoto(url=U["lobby_marble"], alt_text="Lobby", sort_order=1, is_primary=False),
        HotelPhoto(url=U["pool_rooftop"], alt_text="Outdoor pool", sort_order=2, is_primary=False),
    ]
    db.add(h1)
    db.flush()

    rt1a = RoomType(
        hotel_id=h1.id,
        name="Superior King Room — City View",
        description=(
            "High-floor room with king bed, ergonomic work desk, blackout curtains, and a "
            "marble bathroom with rainfall shower."
        ),
        size_sqm=32,
        max_adults=2,
        max_children=1,
        bed_summary="1 extra-large double bed",
        total_units=24,
        base_price_per_night=Decimal("118.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.FREE_CANCEL,
        meal_plan_hint="Breakfast included on flexible rate",
    )
    rt1a.photos = [
        RoomTypePhoto(url=U["room_king"], sort_order=0),
        RoomTypePhoto(url=U["bathroom"], sort_order=1),
    ]
    rt1b = RoomType(
        hotel_id=h1.id,
        name="Executive Suite",
        description="Separate living area, sofa bed, guest washroom, and premium minibar selection.",
        size_sqm=58,
        max_adults=3,
        max_children=2,
        bed_summary="1 king bed + sofa bed",
        total_units=6,
        base_price_per_night=Decimal("245.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.MODERATE,
        meal_plan_hint="Executive lounge access",
    )
    rt1b.photos = [
        RoomTypePhoto(url=U["suite_living"], sort_order=0),
        RoomTypePhoto(url=U["room_king"], sort_order=1),
    ]
    db.add_all([rt1a, rt1b])

    # --- 2. Resort-style (Samarkand) ---
    h2 = Hotel(
        name="Silk Road Oasis Resort",
        slug="silk-road-oasis-resort-samarkand",
        property_type=PropertyType.RESORT,
        star_rating=Decimal("5.0"),
        review_score=Decimal("9.2"),
        review_count=623,
        address_line="88 Registan Avenue",
        city="Samarkand",
        region="Samarkand Region",
        country="Uzbekistan",
        postal_code="140100",
        latitude=Decimal("39.654200"),
        longitude=Decimal("66.959700"),
        tagline="Pool villas, spa rituals, and Registan within walking distance.",
        description=(
            "A low-rise resort arranged around courtyards and water features. Families like the "
            "kids' pool; couples book spa suites. The concierge arranges guided sunrise visits to "
            "nearby monuments."
        ),
        check_in_from=time(15, 0),
        check_out_until=time(11, 0),
        default_currency="USD",
        phone_public="+998 66 555 12 34",
        email_public="hello@sroasis.example.com",
    )
    _attach_amenities(
        h2,
        ["wifi", "parking", "pool", "spa", "gym", "aircon", "restaurant", "bar", "breakfast", "24front", "family", "terrace", "garden", "laundry", "nosmoke"],
        amenities,
    )
    h2.photos = [
        HotelPhoto(url=U["courtyard"], alt_text="Resort courtyard", sort_order=0, is_primary=True),
        HotelPhoto(url=U["pool_rooftop"], alt_text="Main pool", sort_order=1, is_primary=False),
        HotelPhoto(url=U["spa"], alt_text="Spa reception", sort_order=2, is_primary=False),
    ]
    db.add(h2)
    db.flush()

    rt2a = RoomType(
        hotel_id=h2.id,
        name="Deluxe Double — Garden View",
        description="Ground-floor room opening to a private patio with lounge chairs.",
        size_sqm=38,
        max_adults=2,
        max_children=2,
        bed_summary="2 single beds (twin configuration on request)",
        total_units=40,
        base_price_per_night=Decimal("165.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.FREE_CANCEL,
        meal_plan_hint="Half board optional",
    )
    rt2a.photos = [RoomTypePhoto(url=U["room_twin"], sort_order=0), RoomTypePhoto(url=U["courtyard"], sort_order=1)]
    rt2b = RoomType(
        hotel_id=h2.id,
        name="Family Connecting Rooms",
        description="Two interconnecting rooms sharing one entrance — ideal for parents with children.",
        size_sqm=72,
        max_adults=4,
        max_children=3,
        bed_summary="2 double beds + 1 sofa bed",
        total_units=8,
        base_price_per_night=Decimal("289.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.MODERATE,
        meal_plan_hint="Kids' breakfast corner",
    )
    rt2b.photos = [RoomTypePhoto(url=U["suite_living"], sort_order=0)]
    db.add_all([rt2a, rt2b])

    # --- 3. Historic boutique (Bukhara) ---
    h3 = Hotel(
        name="Lyabi House Boutique",
        slug="lyabi-house-boutique-bukhara",
        property_type=PropertyType.GUEST_HOUSE,
        star_rating=Decimal("4.0"),
        review_score=Decimal("8.6"),
        review_count=412,
        address_line="12 Hoja Zayniddin Lane",
        city="Bukhara",
        region="Bukhara Region",
        country="Uzbekistan",
        postal_code="200100",
        latitude=Decimal("39.774900"),
        longitude=Decimal("64.428600"),
        tagline="Traditional courtyard house near Lyabi Hauz.",
        description=(
            "Nine rooms around a shaded courtyard. Staff serve homemade compote on arrival. "
            "Stairs are steep in the heritage wing — request a ground-floor room if needed."
        ),
        check_in_from=time(13, 0),
        check_out_until=time(11, 30),
        default_currency="USD",
        phone_public="+998 65 220 88 11",
        email_public="stay@lyabihouse.example.com",
    )
    _attach_amenities(
        h3,
        ["wifi", "breakfast", "aircon", "terrace", "garden", "24front", "nosmoke", "family"],
        amenities,
    )
    h3.photos = [
        HotelPhoto(url=U["historic"], alt_text="Courtyard facade", sort_order=0, is_primary=True),
        HotelPhoto(url=U["breakfast"], alt_text="Breakfast courtyard", sort_order=1, is_primary=False),
    ]
    db.add(h3)
    db.flush()

    rt3a = RoomType(
        hotel_id=h3.id,
        name="Heritage Double Room",
        description="Hand-carved wooden columns, artisan textiles, modern bathroom behind a hidden door.",
        size_sqm=22,
        max_adults=2,
        max_children=0,
        bed_summary="1 large double bed",
        total_units=5,
        base_price_per_night=Decimal("92.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.MODERATE,
        meal_plan_hint="Continental breakfast included",
    )
    rt3a.photos = [RoomTypePhoto(url=U["room_king"], sort_order=0)]
    rt3b = RoomType(
        hotel_id=h3.id,
        name="Courtyard Twin",
        description="Two single beds, quiet side of the courtyard, compact but comfortable.",
        size_sqm=18,
        max_adults=2,
        max_children=0,
        bed_summary="2 single beds",
        total_units=4,
        base_price_per_night=Decimal("78.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.NON_REFUNDABLE,
        meal_plan_hint=None,
    )
    rt3b.photos = [RoomTypePhoto(url=U["room_twin"], sort_order=0)]
    db.add_all([rt3a, rt3b])

    # --- 4. Serviced apartments (Istanbul) ---
    h4 = Hotel(
        name="Galata Bridge Apartments",
        slug="galata-bridge-apartments-istanbul",
        property_type=PropertyType.APARTMENT,
        star_rating=Decimal("4.0"),
        review_score=Decimal("8.4"),
        review_count=905,
        address_line="44 Kemeraltı Street, Beyoğlu",
        city="Istanbul",
        region="Marmara",
        country="Turkey",
        postal_code="34420",
        latitude=Decimal("41.025600"),
        longitude=Decimal("28.974400"),
        tagline="Self-check-in studios and one-bedroom units with full kitchens.",
        description=(
            "Suited for longer stays: washing machine, induction hob, and weekly housekeeping. "
            "Noise from nearby nightlife can occur on weekends — earplugs provided in each unit."
        ),
        check_in_from=time(15, 0),
        check_out_until=time(10, 0),
        default_currency="EUR",
        phone_public="+90 212 555 90 12",
        email_public="support@galataapt.example.com",
    )
    _attach_amenities(
        h4,
        ["wifi", "aircon", "kitchenette", "laundry", "24front", "nosmoke", "family", "pets"],
        amenities,
    )
    h4.photos = [
        HotelPhoto(url=U["apartment_window"], alt_text="Living area with Bosphorus glimpse", sort_order=0, is_primary=True),
        HotelPhoto(url=U["room_king"], alt_text="Bedroom", sort_order=1, is_primary=False),
    ]
    db.add(h4)
    db.flush()

    rt4a = RoomType(
        hotel_id=h4.id,
        name="Studio — Old Town View",
        description="Open-plan studio on floors 3–5; some units have partial sea view.",
        size_sqm=30,
        max_adults=2,
        max_children=1,
        bed_summary="1 queen bed",
        total_units=14,
        base_price_per_night=Decimal("95.00"),
        currency="EUR",
        cancellation_policy=CancellationPolicy.FREE_CANCEL,
        meal_plan_hint="No meals — kitchen equipped",
    )
    rt4a.photos = [RoomTypePhoto(url=U["apartment_window"], sort_order=0)]
    rt4b = RoomType(
        hotel_id=h4.id,
        name="One-Bedroom Apartment",
        description="Separate bedroom, dining table for four, ideal for remote work weeks.",
        size_sqm=48,
        max_adults=3,
        max_children=2,
        bed_summary="1 king bed + 1 sofa bed",
        # Single rentable unit for this listing — inventory matches one apartment (no double-book same night).
        total_units=1,
        base_price_per_night=Decimal("132.00"),
        currency="EUR",
        cancellation_policy=CancellationPolicy.MODERATE,
        meal_plan_hint=None,
    )
    rt4b.photos = [RoomTypePhoto(url=U["suite_living"], sort_order=0)]
    db.add_all([rt4a, rt4b])

    # --- 5. Design hostel (Berlin) ---
    h5 = Hotel(
        name="Mitte Box Hostel",
        slug="mitte-box-hostel-berlin",
        property_type=PropertyType.HOSTEL,
        star_rating=Decimal("2.0"),
        review_score=Decimal("7.8"),
        review_count=2310,
        address_line="17 Torstrasse",
        city="Berlin",
        region="Berlin",
        country="Germany",
        postal_code="10119",
        latitude=Decimal("52.529800"),
        longitude=Decimal("13.401900"),
        tagline="Pod beds, shared kitchens, and late-night reception.",
        description=(
            "Social hostel with female-only dorms available. Lockers fit cabin-size luggage only; "
            "oversized bags can be stored at reception for a small fee."
        ),
        check_in_from=time(15, 0),
        check_out_until=time(11, 0),
        default_currency="EUR",
        phone_public="+49 30 1234 7770",
        email_public="crew@mittebox.example.com",
    )
    _attach_amenities(
        h5,
        ["wifi", "24front", "laundry", "bar", "breakfast", "nosmoke", "family"],
        amenities,
    )
    h5.photos = [
        HotelPhoto(url=U["hostel_bunk"], alt_text="Dormitory", sort_order=0, is_primary=True),
        HotelPhoto(url=U["lobby_marble"], alt_text="Common lounge", sort_order=1, is_primary=False),
    ]
    db.add(h5)
    db.flush()

    rt5a = RoomType(
        hotel_id=h5.id,
        name="Bed in 8-Bed Mixed Dormitory",
        description="Individual reading light, USB socket, privacy curtain on each pod.",
        size_sqm=28,
        max_adults=1,
        max_children=0,
        bed_summary="1 bunk bed (assigned pod)",
        total_units=32,
        base_price_per_night=Decimal("34.00"),
        currency="EUR",
        cancellation_policy=CancellationPolicy.FREE_CANCEL,
        meal_plan_hint="Buffet breakfast add-on",
    )
    rt5a.photos = [RoomTypePhoto(url=U["hostel_bunk"], sort_order=0)]
    rt5b = RoomType(
        hotel_id=h5.id,
        name="Twin Private Room — Shared Bathroom",
        description="Lockable private room; bathrooms and showers in the corridor.",
        size_sqm=12,
        max_adults=2,
        max_children=0,
        bed_summary="2 bunk beds or 2 singles (assigned at check-in)",
        total_units=10,
        base_price_per_night=Decimal("79.00"),
        currency="EUR",
        cancellation_policy=CancellationPolicy.NON_REFUNDABLE,
        meal_plan_hint=None,
    )
    rt5b.photos = [RoomTypePhoto(url=U["room_twin"], sort_order=0)]
    db.add_all([rt5a, rt5b])

    # --- 6. B&B (Tashkent outskirts) ---
    h6 = Hotel(
        name="Chorsu Garden Bed & Breakfast",
        slug="chorsu-garden-bed-breakfast-tashkent",
        property_type=PropertyType.BED_AND_BREAKFAST,
        star_rating=Decimal("3.5"),
        review_score=Decimal("8.7"),
        review_count=156,
        address_line="3 Labzak Lane",
        city="Tashkent",
        region="Tashkent Region",
        country="Uzbekistan",
        postal_code="100070",
        latitude=Decimal("41.326400"),
        longitude=Decimal("69.234800"),
        tagline="Homemade jams, garden seating, and hosts who remember your name.",
        description=(
            "Six rooms in a converted family home. Trams to Chorsu bazaar stop two blocks away. "
            "No elevator — luggage help available on request."
        ),
        check_in_from=time(12, 0),
        check_out_until=time(10, 30),
        default_currency="USD",
        phone_public="+998 90 777 44 22",
        email_public="hosts@chorsugarden.example.com",
    )
    _attach_amenities(
        h6,
        ["wifi", "breakfast", "garden", "terrace", "aircon", "nosmoke", "parking", "pets"],
        amenities,
    )
    h6.photos = [
        HotelPhoto(url=U["garden"], alt_text="Garden breakfast", sort_order=0, is_primary=True),
        HotelPhoto(url=U["breakfast"], alt_text="Jam selection", sort_order=1, is_primary=False),
    ]
    db.add(h6)
    db.flush()

    rt6a = RoomType(
        hotel_id=h6.id,
        name="Garden Double",
        description="Ground floor, direct access to the terrace; slightly smaller bathroom.",
        size_sqm=20,
        max_adults=2,
        max_children=1,
        bed_summary="1 double bed",
        total_units=3,
        base_price_per_night=Decimal("61.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.FREE_CANCEL,
        meal_plan_hint="Full breakfast included",
    )
    rt6a.photos = [RoomTypePhoto(url=U["room_king"], sort_order=0)]
    rt6b = RoomType(
        hotel_id=h6.id,
        name="Attic Single",
        description="Cozy top-floor room; skylight; compact shower.",
        size_sqm=14,
        max_adults=1,
        max_children=0,
        bed_summary="1 single bed",
        total_units=2,
        base_price_per_night=Decimal("44.00"),
        currency="USD",
        cancellation_policy=CancellationPolicy.MODERATE,
        meal_plan_hint="Continental breakfast",
    )
    rt6b.photos = [RoomTypePhoto(url=U["room_twin"], sort_order=0)]
    db.add_all([rt6a, rt6b])

    db.flush()

    # --- Sample reviews (unique user per hotel) ---
    u_demo = users["demo@guest.test"]
    u_polina = users["polina.k@example.com"]
    u_alex = users["alex.meyer@example.com"]

    db.add_all(
        [
            Review(
                hotel_id=h1.id,
                user_id=u_demo.id,
                score=Decimal("9.0"),
                title="Reliable airport hotel",
                body="Late arrival after midnight — front desk was fast. Soundproof windows actually work.",
                stay_month_label="April 2026",
            ),
            Review(
                hotel_id=h2.id,
                user_id=u_polina.id,
                score=Decimal("9.4"),
                title="Kids loved the pool",
                body="We booked connecting rooms. Pool towels run out by noon on weekends — go early.",
                stay_month_label="March 2026",
            ),
            Review(
                hotel_id=h4.id,
                user_id=u_alex.id,
                score=Decimal("8.2"),
                title="Great for a week of remote work",
                body="Kitchen had everything. Friday noise from the street until ~1am — otherwise perfect.",
                stay_month_label="February 2026",
            ),
        ]
    )

    # --- Sample booking (edge-case demo: consumes inventory metadata) ---
    db.add(
        Booking(
            user_id=u_demo.id,
            room_type_id=rt1a.id,
            check_in=date(2026, 6, 1),
            check_out=date(2026, 6, 4),
            num_rooms=1,
            adults=2,
            children=0,
            status=BookingStatus.CONFIRMED,
            total_price=Decimal("354.00"),
            currency="USD",
            guest_special_requests="High floor away from elevator, please.",
            contact_email=u_demo.email,
            contact_phone=u_demo.phone,
        )
    )

    db.flush()
    log.info("Seed completed: hotels, room types, reviews, sample booking.")


def run() -> None:
    logging.basicConfig(level=logging.INFO)
    db = SessionLocal()
    try:
        am = seed_amenities(db)
        db.commit()
        us = seed_users(db)
        db.commit()
        seed_hotels(db, am, us)
        db.commit()
        seed_restaurant_spa(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
