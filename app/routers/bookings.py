from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.booking import Booking
from app.models.car import Car
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.auth import get_current_user

router = APIRouter(prefix='/bookings', tags=['Bookings'])

@router.post('/', response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user) # FastAPI проверяет токен и достает пользователя
):
    '''Проверка корректности дат'''
    if booking_data.start_date >= booking_data.end_date:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'Дата окончания должна быть позже даты начала'
        )

    '''Поиск машины'''
    result = await db.execute(select(Car).where(Car.id == booking_data.car_id))
    car = result.scalars().first()
    if not car:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = 'Машина не найдена')

    if car.status != 'available':
        raise HTTPException(status_code = status.HTTP_400_BAD_REQUEST, detail = 'Машина недоступна для бронирования')

    '''Поиск пересекающихся брони'''
    overlapping_bookings = await db.execute(
        select(Booking).where(
            and_(
                Booking.car_id == booking_data.car_id,
                Booking.status == 'active',
                Booking.start_date <= booking_data.end_date,
                Booking.end_date >= booking_data.start_date
            )
        )
    )

    if overlapping_bookings.scalars().first():
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'Машина уже забронирована на эти даты'
        )

    '''Создание брони'''
    new_booking = Booking(
        user_id = current_user.id,
        car_id = booking_data.car_id,
        start_date = booking_data.start_date,
        end_date = booking_data.end_date,
        status = 'active'
    )
    db.add(new_booking)

    '''Изменение статуса машины на "booked" (чтобы она пропала с карты)'''
    car.status = 'booked'

    '''Сохранение'''
    await db.commit()

    from sqlalchemy.orm import selectinload
    
    result = await db.execute(
        select(Booking)
        .options(selectinload(Booking.car).selectinload(Car.parking_spot))
        .where(Booking.id == new_booking.id)
    )
    final_booking = result.scalars().first()
    
    return final_booking



@router.get('/my', response_model=List[BookingResponse])
async def get_my_bookings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    '''Поиск брони только для текущего пользователя'''
    result = await db.execute(
        select(Booking)
        .options(selectinload(Booking.car).selectinload(Car.parking_spot))
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.start_date.desc())
    )
    return result.scalars().all()



@router.delete('/{booking_id}', status_code=204)
async def cancel_booking(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    '''Поиск брони'''
    result = await db.execute(select(Booking).where(Booking.id == booking_id))
    booking = result.scalars().first()

    if not booking:
        raise HTTPException(status_code = 404, detail = 'Бронь не найдена')

    '''Проверка: Эта бронь текущего пользователя (или админа)'''
    if booking.user_id != current_user.id:
        raise HTTPException(status_code = 403, detail = 'Вы не можете отменить чужую бронь')

    '''Возвращение машине статус available'''
    car_result = await db.execute(select(Car).where(Car.id == booking.car_id))
    car = car_result.scalars().first()
    if car:
        car.status = 'available'

    '''Меняем статус брони на cancelled'''
    booking.status = 'cancelled'
    await db.commit()
    return None
