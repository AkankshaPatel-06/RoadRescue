
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Text,
    ForeignKey,
    Numeric
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    mechanic_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("mechanics.id"),
        nullable=False
    )

    service_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    estimated_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    mechanic = relationship(
        "Mechanic",
        back_populates="services"
    )
