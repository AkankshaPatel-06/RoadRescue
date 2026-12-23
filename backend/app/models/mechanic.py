
from sqlalchemy import Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Mechanic(Base):
    __tablename__ = "mechanics"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    workshop_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    experience_years: Mapped[int | None] = mapped_column(
        Integer,
        default=0,
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    latitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    longitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    is_available: Mapped[bool | None] = mapped_column(
        Boolean,
        default=True,
        nullable=True
    )

    user = relationship(
        "User",
        back_populates="mechanic_profile"
    )

    services = relationship(
        "Service",
        back_populates="mechanic",
        cascade="all, delete-orphan"
    )

    assistance_requests = relationship(
        "AssistanceRequest",
        back_populates="mechanic"
    )
