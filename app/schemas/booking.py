from pydantic import BaseModel
from datetime import date
from typing import Optional
from app.schemas.car import Optional
from app.schemas.car import CarResponse

class BookingCreate(BaseModel):
    car_id: int
    start_date: date
    end_date: date

class BookingResponse(BaseModel):
    id: int
    user_id: int
    car_id: int
    start_date: date
    end_date: date
    status: str
    car: Optional[CarResponse] = None

    class Config:
        from_attributes = True