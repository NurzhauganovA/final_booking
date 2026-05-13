"""Restaurant menu, restaurant bookings, spa treatments, spa bookings, service payments.

Revision ID: 202605150003
Revises: 202605140002
Create Date: 2026-05-15

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "202605150003"
down_revision: Union[str, None] = "202605140002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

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
    op.create_table(
        "menu_categories",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "menu_items",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False, server_default="EUR"),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.ForeignKeyConstraint(["category_id"], ["menu_categories.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_menu_items_category_id"), "menu_items", ["category_id"], unique=False)

    op.create_table(
        "spa_treatments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False, server_default="EUR"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "restaurant_bookings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("booking_date", sa.Date(), nullable=False),
        sa.Column("booking_time", sa.Time(), nullable=False),
        sa.Column("party_size", sa.Integer(), nullable=False),
        sa.Column("status", booking_status_enum, nullable=False, server_default=sa.text("'pending'::booking_status_enum")),
        sa.Column("total_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_restaurant_bookings_user_id"), "restaurant_bookings", ["user_id"], unique=False)
    op.create_index(op.f("ix_restaurant_bookings_booking_date"), "restaurant_bookings", ["booking_date"], unique=False)

    op.create_table(
        "restaurant_booking_lines",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("restaurant_booking_id", sa.Integer(), nullable=False),
        sa.Column("menu_item_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.ForeignKeyConstraint(["menu_item_id"], ["menu_items.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["restaurant_booking_id"], ["restaurant_bookings.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_restaurant_booking_lines_restaurant_booking_id"),
        "restaurant_booking_lines",
        ["restaurant_booking_id"],
        unique=False,
    )

    op.create_table(
        "spa_bookings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("treatment_id", sa.Integer(), nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", booking_status_enum, nullable=False, server_default=sa.text("'pending'::booking_status_enum")),
        sa.Column("total_price", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["treatment_id"], ["spa_treatments.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_spa_bookings_user_id"), "spa_bookings", ["user_id"], unique=False)
    op.create_index(op.f("ix_spa_bookings_start_at"), "spa_bookings", ["start_at"], unique=False)

    op.create_table(
        "service_payments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("restaurant_booking_id", sa.Integer(), nullable=True),
        sa.Column("spa_booking_id", sa.Integer(), nullable=True),
        sa.Column("amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("provider", sa.String(length=40), nullable=False, server_default="test_simulator"),
        sa.Column("pan_masked", sa.String(length=32), nullable=False),
        sa.Column("pan_last_four", sa.String(length=4), nullable=False),
        sa.Column("pan_bin", sa.String(length=8), nullable=True),
        sa.Column("cardholder_name", sa.String(length=120), nullable=False),
        sa.Column("exp_month", sa.Integer(), nullable=False),
        sa.Column("exp_year", sa.Integer(), nullable=False),
        sa.Column("failure_reason", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.CheckConstraint(
            "(restaurant_booking_id IS NOT NULL AND spa_booking_id IS NULL) "
            "OR (restaurant_booking_id IS NULL AND spa_booking_id IS NOT NULL)",
            name="ck_service_payment_one_target",
        ),
        sa.ForeignKeyConstraint(["restaurant_booking_id"], ["restaurant_bookings.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["spa_booking_id"], ["spa_bookings.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_service_payments_restaurant_booking_id"),
        "service_payments",
        ["restaurant_booking_id"],
        unique=False,
    )
    op.create_index(op.f("ix_service_payments_spa_booking_id"), "service_payments", ["spa_booking_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_service_payments_spa_booking_id"), table_name="service_payments")
    op.drop_index(op.f("ix_service_payments_restaurant_booking_id"), table_name="service_payments")
    op.drop_table("service_payments")
    op.drop_index(op.f("ix_spa_bookings_start_at"), table_name="spa_bookings")
    op.drop_index(op.f("ix_spa_bookings_user_id"), table_name="spa_bookings")
    op.drop_table("spa_bookings")
    op.drop_index(op.f("ix_restaurant_booking_lines_restaurant_booking_id"), table_name="restaurant_booking_lines")
    op.drop_table("restaurant_booking_lines")
    op.drop_index(op.f("ix_restaurant_bookings_booking_date"), table_name="restaurant_bookings")
    op.drop_index(op.f("ix_restaurant_bookings_user_id"), table_name="restaurant_bookings")
    op.drop_table("restaurant_bookings")
    op.drop_table("spa_treatments")
    op.drop_index(op.f("ix_menu_items_category_id"), table_name="menu_items")
    op.drop_table("menu_items")
    op.drop_table("menu_categories")
