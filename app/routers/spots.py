from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.parking_spot import ParkingSpot
from app.schemas.parking_spot import ParkingSpotResponse
from typing import List

router = APIRouter(prefix = '/spots', tags = ['Parking Spots'])

@router.get("/", response_model=List[ParkingSpotResponse])
async def get_all_spots(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingSpot))
    spots = result.scalars().all()
    return spots