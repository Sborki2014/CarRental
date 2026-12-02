from pydantic import BaseModel
from typing import Optional
from app.schemas.parking_spot import ParkingSpotResponse

class CarResponse(BaseModel):
    id: int
    brand: str
    model: str
    plate_number: str
    price_per_day: float
    status: str

    '''Сохранение информации о стоянке, чтобы фронтенд знал координаты'''
    parking_spot: Optional[ParkingSpotResponse] = None

    class Config:
        form_attributes = True

class CarCreate(BaseModel):
    brand: str
    model: str
    plate_number: str
    price_per_day: float
    parking_spot_id: int