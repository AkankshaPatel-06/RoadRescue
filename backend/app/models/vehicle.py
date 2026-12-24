
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    customer_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    vehicle_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    brand: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    model: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    registration_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    fuel_type: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    customer = relationship(
        "Customer",
        back_populates="vehicles"
    )

    assistance_requests = relationship(
        "AssistanceRequest",
        back_populates="vehicle"
    )
