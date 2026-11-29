from datetime import date

from pydantic import BaseModel, Field

from models.menu import Menu
from models.order import OrderStatus
from models.product import Product


class OrderLineCreate(BaseModel):
    product_id: int | None = None
    menu_id: int | None = None
    quantity: int = Field(default=1, gt=0)


class OrderCreate(BaseModel):
    pickup_date: date
    lines: list[OrderLineCreate] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderLinePublic(BaseModel):
    product: Product | None
    menu: Menu | None
    quantity: int
    unit_price_cents: int


class OrderPublic(BaseModel):
    id: int
    user_id: int
    pickup_date: date
    status: OrderStatus
    lines: list[OrderLinePublic]
