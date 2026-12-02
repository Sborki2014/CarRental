from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.car import Car
from app.schemas.car import CarResponse
from typing import List, Optional

router = APIRouter(prefix='/cars', tags=['Cars'])

@router.get('/', response_model=List[CarResponse])
async def get_cars(
    status: Optional[str] = Query('available', description='Фильтр по статусу (по умолчанию "available")'),
    db: AsyncSession = Depends(get_db)
):

    '''Selectinload нужен чтобы одним запросом подгрузить связанные стоянки'''
    query = select(Car).options(selectinload(Car.parking_spot))

    if status:
        query = query.where(Car.status == status)

    result = await db.execute(query)
    cars = result.scalars().all()
    return cars



@router.get('/{car_id}', response_model=CarResponse)
async def get_car(car_id: int, db: AsyncSession = Depends(get_db)):
    '''selectinload обязателен иначе parking_spot будет None'''
    query = select(Car).options(selectinload(Car.parking_spot)).where(Car.id == car_id)
    result = await db.execute(query)
    car = result.scalars().first()

    if not car:
        raise HTTPException(status_code=404, detail='Машина не найдена')
    
    return car