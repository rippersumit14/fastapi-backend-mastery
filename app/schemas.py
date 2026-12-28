from datetime import datetime

from sqlmodel import Field, SQLModel

from app.database.models import ShipmentStatus


class BaseShipment(SQLModel):
    content: str
    weight: float = Field(le=25)
    destination: int


class ShipmentCreate(BaseShipment):
    pass


class ShipmentUpdate(SQLModel):
    content: str | None = Field(default=None)
    weight: float | None = Field(default=None, le=25)
    destination: int | None = Field(default=None)
    status: ShipmentStatus | None = Field(default=None)
    estimated_delivery: datetime | None = Field(default=None)
