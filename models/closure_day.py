from datetime import date

from sqlmodel import SQLModel, Field


class ClosureDay(SQLModel, table=True):
    __tablename__ = "closure_day"

    day: date = Field(primary_key=True)
    reason: str | None = None
