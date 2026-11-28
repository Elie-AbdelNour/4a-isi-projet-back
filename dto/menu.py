from datetime import date

from pydantic import BaseModel, Field

from models.menu import MenuAvailability
from models.product import Product


class MenuItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)


class MenuCreate(BaseModel):
    name: str
    description: str | None = None
    price_cents: int = Field(ge=0)
    items: list[MenuItemCreate] = Field(min_length=1)


class MenuUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price_cents: int | None = Field(default=None, ge=0)
    items: list[MenuItemCreate] | None = Field(default=None, min_length=1)


class AvailabilityCreate(BaseModel):
    start_date: date
    end_date: date


class MenuItemPublic(BaseModel):
    product: Product
    quantity: int


class MenuPublic(BaseModel):
    id: int
    name: str
    description: str | None
    price_cents: int
    items: list[MenuItemPublic]
    availabilities: list[MenuAvailability]
