from datetime import date

from sqlmodel import SQLModel, Field, Relationship

from models.product import Product


class Menu(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str | None = None
    price_cents: int
    is_deleted: bool = False

    # delete-orphan removes the old items from the database when the list is replaced
    # https://docs.sqlalchemy.org/en/20/orm/cascades.html#delete-orphan
    items: list["MenuItem"] = Relationship(sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    availabilities: list["MenuAvailability"] = Relationship()


class MenuItem(SQLModel, table=True):
    __tablename__ = "menu_item"

    menu_id: int | None = Field(default=None, foreign_key="menu.id", primary_key=True)
    product_id: int = Field(foreign_key="product.id", primary_key=True)
    quantity: int = 1

    product: Product = Relationship()


class MenuAvailability(SQLModel, table=True):
    __tablename__ = "menu_availability"

    id: int | None = Field(default=None, primary_key=True)
    menu_id: int = Field(foreign_key="menu.id")
    start_date: date
    end_date: date
