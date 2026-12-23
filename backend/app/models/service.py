
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from app.database import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)

    mechanic_id = Column(
        Integer,
        ForeignKey("mechanics.id"),
        nullable=False
    )

    service_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    estimated_price = Column(Numeric(10, 2), nullable=True)

    mechanic = relationship("Mechanic", back_populates="services")
