from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List
from sqlalchemy.orm import selectinload
from datetime import date, timedelta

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
    # Проверка существования пользователя
    if not current_user or not current_user.id:
        raise HTTPException(status_code=401, detail='Пользователь не авторизован')

    today = date.today()
    one_year_later = today + timedelta(days=365)


    # Проверки дат
    if booking_data.start_date < today:
        raise HTTPException(status_code=400, detail='Дата начала не может быть в прошлом')
    if booking_data.start_date >= booking_data.end_date:
        raise HTTPException(status_code=400, detail='Дата окончания должна быть позже даты начала')
    if booking_data.end_date > one_year_later:
        raise HTTPException(status_code=400, detail=f'Максимальный срок бронирования — 1 год')


    # Поиск машины
    result = await db.execute(select(Car).where(Car.id == booking_data.car_id))
    car = result.scalars().first()
    if not car:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = 'Машина не найдена')


    # Проверка пересечения
    overlapping = await db.execute(
        select(Booking).where(
            and_(
                Booking.car_id == booking_data.car_id,
                Booking.status == 'active',
                Booking.start_date <= booking_data.end_date,
                Booking.end_date >= booking_data.start_date
            )
        )
    )
    if overlapping.scalars().first():
        raise HTTPException(status_code=400, detail='Машина уже забронирована на эти даты')


    # Создание брони
    new_booking = Booking(
        user_id = current_user.id,
        car_id = booking_data.car_id,
        start_date = booking_data.start_date,
        end_date = booking_data.end_date,
        status = 'active'
    )
    db.add(new_booking)
    
    
    # Сохраняем
    try:
        await db.commit()
        await db.refresh(new_booking)  # Получаем id и created_at из базы
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f'Ошибка сохранения брони: {str(e)}')

    # Загружаем бронь со связями для ответа
    try:
        final_result = await db.execute(
            select(Booking)
            .options(selectinload(Booking.car).selectinload(Car.parking_spot))
            .where(Booking.id == new_booking.id)
        )
        final_booking = final_result.scalars().first()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'Ошибка загрузки брони: {str(e)}')

    if not final_booking:
        raise HTTPException(status_code=500, detail='Бронь создана, но не найдена в базе')

    return final_booking



@router.get('/my', response_model=List[BookingResponse])
async def get_my_bookings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Поиск брони только для текущего пользователя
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
    # Поиск брони
    result = await db.execute(select(Booking).where(Booking.id == booking_id))
    booking = result.scalars().first()

    if not booking:
        raise HTTPException(status_code = 404, detail = 'Бронь не найдена')

    # Проверка: Эта бронь текущего пользователя (или админа)
    if booking.user_id != current_user.id:
        raise HTTPException(status_code = 403, detail = 'Вы не можете отменить чужую бронь')

    # Возвращение машине статус available
    car_result = await db.execute(select(Car).where(Car.id == booking.car_id))
    car = car_result.scalars().first()
    if car:
        car.status = 'available'

    # Меняем статус брони на cancelled
    booking.status = 'cancelled'
    await db.commit()
    return None

@router.get('/car/{car_id}/busy-dates', response_model=List[dict])
async def get_car_busy_dates(car_id: int, db: AsyncSession = Depends(get_db)):
    # Ищем все активные брони для этой машины
    result = await db.execute(
        select(Booking).where(
            and_(Booking.car_id == car_id, Booking.status == 'active')
        )
    )
    bookings = result.scalars().all()
    
    # Возвращаем только даты
    return [{'start_date': b.start_date, 'end_date': b.end_date} for b in bookings]