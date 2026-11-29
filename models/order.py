from datetime import date
from enum import StrEnum

from sqlalchemy import Enum
from sqlmodel import SQLModel, Field, Relationship

from models.menu import Menu
from models.product import Product


class OrderStatus(StrEnum):
    PENDING = "pending"
    PICKED_UP = "picked_up"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class Order(SQLModel, table=True):
    __tablename__ = "orders"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    pickup_date: date
    # same as UserRole, see models/user.py
    status: OrderStatus = Field(
        default=OrderStatus.PENDING,
        sa_type=Enum(OrderStatus, values_callable=lambda statuses: [s.value for s in statuses]),
    )

    lines: list["OrderLine"] = Relationship()


class OrderLine(SQLModel, table=True):
    __tablename__ = "order_line"

    id: int | None = Field(default=None, primary_key=True)
    order_id: int | None = Field(default=None, foreign_key="orders.id")
    product_id: int | None = Field(default=None, foreign_key="product.id")
    menu_id: int | None = Field(default=None, foreign_key="menu.id")
    quantity: int
    unit_price_cents: int

    product: Product | None = Relationship()
    menu: Menu | None = Relationship()
