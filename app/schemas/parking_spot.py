from pydantic import BaseModel

class ParkingSpotResponse(BaseModel):
    id: int
    name: str
    address: str
    lat: float
    lng: float

    class Config:
        from_attributes = True