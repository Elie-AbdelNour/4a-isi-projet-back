from sqlmodel import SQLModel, Field


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str | None = None
    price_cents: int
    stock: int = 0
    is_available: bool = True
    is_deleted: bool = False
