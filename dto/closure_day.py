from datetime import date

from pydantic import BaseModel


class ClosureDayCreate(BaseModel):
    day: date
    reason: str | None = None
