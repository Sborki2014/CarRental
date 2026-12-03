from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, not_, exists
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models.car import Car
from app.models.user import User
from app.models.booking import Booking
from app.schemas.car import CarResponse, CarCreate
from app.auth import get_current_admin
from app.models.parking_spot import ParkingSpot

router = APIRouter(prefix='/cars', tags=['Cars'])

@router.get("/", response_model=List[CarResponse])
async def get_cars(
    db: AsyncSession = Depends(get_db)
):
    today = date.today()
    
    # Логика: если есть бронь, где start_date <= today <= end_date, то машина занята сейчас
    busy_cars_subquery = (
        select(Booking.car_id)
        .where(
            and_(
                Booking.status == "active",
                Booking.start_date <= today,
                Booking.end_date >= today
            )
        )
    )
    
    query = (
        select(Car)
        .options(selectinload(Car.parking_spot))
        .where(Car.id.not_in(busy_cars_subquery))
    )
    
    result = await db.execute(query)
    cars = result.scalars().all()
    return cars



@router.post('/', response_model=CarResponse, status_code=201)
async def create_car(
    car_data: CarCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    # Проверка: Существует ли стоянка
    spot_result = await db.execute(select(ParkingSpot).where(ParkingSpot.id == car_data.parking_spot_id))
    if not spot_result.scalars().first():
        raise HTTPException(status_code = 404, detail = 'Стоянка не найдена')

    new_car = Car(**car_data.model_dump(), status='available')
    db.add(new_car)
    await db.commit()

    # Подгружаем стоянку для ответа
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
    # Поиск машины
    result = await db.execute(select(Car).where(Car.id == car_id))
    car = result.scalars().first()
    if not car:
        raise HTTPException(status_code = 404, detail = 'Машина не найдена')

    # Проверка: Есть ли активные брони на эту машину
    booking_result = await db.execute(
        select(Booking).where(Booking.car_id == car_id, Booking.status == 'active')
    )
    if booking_result.scalars().first():
        raise HTTPException(status_code = 400, detail = 'Нельзя удалить машину, у нее есть активные брони')

    await db.delete(car)
    await db.commit()
    return None
