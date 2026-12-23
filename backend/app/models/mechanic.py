
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Mechanic(Base):
    __tablename__ = "mechanics"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    workshop_name = Column(String(150), nullable=True)
    experience_years = Column(Integer, default=0)
    address = Column(String(255), nullable=True)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    is_available = Column(Boolean, default=True)

    user = relationship("User", back_populates="mechanic_profile")

    services = relationship(
        "Service",
        back_populates="mechanic",
        cascade="all, delete-orphan"
    )

    assistance_requests = relationship(
        "AssistanceRequest",
        back_populates="mechanic"
    )
