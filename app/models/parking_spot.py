from sqlalchemy import String, Double
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from app.models import Base

class ParkingSpot(Base):
    __tablename__ = 'parking_spots'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(100), nullable=False)
    lat: Mapped[float] = mapped_column(Double, nullable=False)
    let: Mapped[float] = mapped_column(Double, nullable=False)

    cars: Mapped[List['Car']] = relationship(back_populates='parking_spot')