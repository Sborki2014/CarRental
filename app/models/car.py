from sqlalchemy import String, Double, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from app.models import Base

class Car(Base):
    __tablename__ = 'cars'

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    plate_number: Mapped[str] = mapped_column(String(25), unique=True, nullable=False)
    price_per_day: Mapped[float] = mapped_column(Double, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="available")
    parking_spot_id: Mapped[int] = mapped_column(ForeignKey("parking_spots.id"))

    parking_spot: Mapped["ParkingSpot"] = relationship(back_populates="cars")
    bookings: Mapped[List["Booking"]] = relationship(back_populates="car")