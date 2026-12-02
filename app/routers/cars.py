from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.database import get_db
from app.models.car import Car
from app.models.user import User
from app.models.booking import Booking
from app.schemas.car import CarResponse, CarCreate
from app.auth import get_current_admin
from app.models.parking_spot import ParkingSpot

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



@router.post('/', response_model=CarResponse, status_code=201)
async def create_car(
    car_data: CarCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    '''Проверка: Существует ли стоянка'''
    spot_result = await db.execute(select(ParkingSpot).where(ParkingSpot.id == car_data.parking_spot_id))
    if not spot_result.scalars().first():
        raise HTTPException(status_code = 404, detail = 'Стоянка не найдена')

    new_car = Car(**car_data.model_dump(), status='available')
    db.add(new_car)
    await db.commit()

    '''Подгружаем стоянку для ответа'''
    result = await db.execute(
        select(Car).options(selectinload(Car.parking_spot)).where(Car.id == new_car.id)
    )
    return result.scalars().first()



@router.delete('/{car_id}', status_code=204)
async def delete_car(
    car_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    '''Поиск машины'''
    result = await db.execute(select(Car).where(Car.id == car_id))
    car = result.scalars().first()
    if not car:
        raise HTTPException(status_code = 404, detail = 'Машина не найдена')

    '''Проверка: Есть ли активные брони на эту машину'''
    booking_result = await db.execute(
        select(Booking).where(Booking.car_id == car_id, Booking.status == 'active')
    )
    if booking_result.scalars().first():
        raise HTTPException(status_code = 400, detail = 'Нельзя удалить машину, у нее есть активные брони')

    await db.delete(car)
    await db.commit()
    return None
