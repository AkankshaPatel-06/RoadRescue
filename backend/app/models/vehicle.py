
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    vehicle_type = Column(String(50), nullable=False)
    brand = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    registration_number = Column(
        String(30),
        unique=True,
        nullable=False
    )

    fuel_type = Column(String(30), nullable=True)

    customer = relationship("Customer", back_populates="vehicles")

    assistance_requests = relationship(
        "AssistanceRequest",
        back_populates="vehicle"
    )
