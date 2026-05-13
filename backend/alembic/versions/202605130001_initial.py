"""Initial schema: Booking-style hotels, room types, bookings, reviews.

Revision ID: 202605130001
Revises:
Create Date: 2026-05-13

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "202605130001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


property_type_enum = postgresql.ENUM(
    "hotel",
    "apartment",
    "resort",
    "guest_house",
    "hostel",
    "bed_and_breakfast",
    name="property_type_enum",
    create_type=False,
)

cancellation_policy_enum = postgresql.ENUM(
    "free_cancel",
    "moderate",
    "non_refundable",
    name="cancellation_policy_enum",
    create_type=False,
)

booking_status_enum = postgresql.ENUM(
    "pending",
    "confirmed",
    "cancelled_by_guest",
    "cancelled_by_property",
    "completed",
    "no_show",
    name="booking_status_enum",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    property_type_enum.create(bind, checkfirst=True)
    cancellation_policy_enum.create(bind, checkfirst=True)
    booking_status_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("phone", sa.String(length=40), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "amenities",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_amenities_category"), "amenities", ["category"], unique=False)

    op.create_table(
        "hotels",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("slug", sa.String(length=320), nullable=False),
        sa.Column("property_type", property_type_enum, nullable=False),
        sa.Column("star_rating", sa.Numeric(precision=2, scale=1), nullable=True),
        sa.Column("review_score", sa.Numeric(precision=3, scale=1), nullable=True),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("address_line", sa.String(length=400), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("region", sa.String(length=120), nullable=True),
        sa.Column("country", sa.String(length=120), nullable=False),
        sa.Column("postal_code", sa.String(length=32), nullable=True),
        sa.Column("latitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("longitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("tagline", sa.String(length=500), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("check_in_from", sa.Time(), nullable=False),
        sa.Column("check_out_until", sa.Time(), nullable=False),
        sa.Column("default_currency", sa.String(length=3), nullable=False, server_default="USD"),
        sa.Column("phone_public", sa.String(length=60), nullable=True),
        sa.Column("email_public", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_hotels_city"), "hotels", ["city"], unique=False)
    op.create_index(op.f("ix_hotels_country"), "hotels", ["country"], unique=False)
    op.create_index(op.f("ix_hotels_slug"), "hotels", ["slug"], unique=True)

    op.create_table(
        "hotel_photos",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("hotel_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(length=800), nullable=False),
        sa.Column("alt_text", sa.String(length=300), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.ForeignKeyConstraint(["hotel_id"], ["hotels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "hotel_amenities",
        sa.Column("hotel_id", sa.Integer(), nullable=False),
        sa.Column("amenity_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["amenity_id"], ["amenities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["hotel_id"], ["hotels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("hotel_id", "amenity_id"),
    )

    op.create_table(
        "room_types",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("hotel_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("size_sqm", sa.Integer(), nullable=True),
        sa.Column("max_adults", sa.Integer(), nullable=False),
        sa.Column("max_children", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("bed_summary", sa.String(length=200), nullable=False),
        sa.Column("total_units", sa.Integer(), nullable=False),
        sa.Column("base_price_per_night", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("cancellation_policy", cancellation_policy_enum, nullable=False),
        sa.Column("meal_plan_hint", sa.String(length=200), nullable=True),
        sa.ForeignKeyConstraint(["hotel_id"], ["hotels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_room_types_hotel_id"), "room_types", ["hotel_id"], unique=False)

    op.create_table(
        "room_type_photos",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("room_type_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(length=800), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["room_type_id"], ["room_types.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "bookings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("room_type_id", sa.Integer(), nullable=False),
        sa.Column("check_in", sa.Date(), nullable=False),
        sa.Column("check_out", sa.Date(), nullable=False),
        sa.Column("num_rooms", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("adults", sa.Integer(), nullable=False),
        sa.Column("children", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "status",
            booking_status_enum,
            nullable=False,
            server_default=sa.text("'confirmed'::booking_status_enum"),
        ),
        sa.Column("total_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("guest_special_requests", sa.Text(), nullable=True),
        sa.Column("contact_email", sa.String(length=255), nullable=True),
        sa.Column("contact_phone", sa.String(length=40), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["room_type_id"], ["room_types.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_bookings_check_in"), "bookings", ["check_in"], unique=False)
    op.create_index(op.f("ix_bookings_check_out"), "bookings", ["check_out"], unique=False)
    op.create_index(op.f("ix_bookings_room_type_id"), "bookings", ["room_type_id"], unique=False)
    op.create_index(op.f("ix_bookings_user_id"), "bookings", ["user_id"], unique=False)

    op.create_table(
        "reviews",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("hotel_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("score", sa.Numeric(precision=3, scale=1), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("stay_month_label", sa.String(length=40), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["hotel_id"], ["hotels.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "hotel_id", name="uq_review_user_hotel"),
    )
    op.create_index(op.f("ix_reviews_hotel_id"), "reviews", ["hotel_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_reviews_hotel_id"), table_name="reviews")
    op.drop_table("reviews")

    op.drop_index(op.f("ix_bookings_user_id"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_room_type_id"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_check_out"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_check_in"), table_name="bookings")
    op.drop_table("bookings")

    op.drop_table("room_type_photos")

    op.drop_index(op.f("ix_room_types_hotel_id"), table_name="room_types")
    op.drop_table("room_types")

    op.drop_table("hotel_amenities")

    op.drop_table("hotel_photos")

    op.drop_index(op.f("ix_hotels_slug"), table_name="hotels")
    op.drop_index(op.f("ix_hotels_country"), table_name="hotels")
    op.drop_index(op.f("ix_hotels_city"), table_name="hotels")
    op.drop_table("hotels")

    op.drop_index(op.f("ix_amenities_category"), table_name="amenities")
    op.drop_table("amenities")

    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    bind = op.get_bind()
    booking_status_enum.drop(bind, checkfirst=True)
    cancellation_policy_enum.drop(bind, checkfirst=True)
    property_type_enum.drop(bind, checkfirst=True)
