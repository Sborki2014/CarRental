import asyncio
from sqlalchemy import select
from app.database import async_session_maker
from passlib.context import CryptContext

from app.models.role import Role
from app.models.user import User
from app.models.parking_spot import ParkingSpot
from app.models.car import Car
from app.models.booking import Booking



# Настройка хеширования пароля
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

async def seed_data():
    # Асинхронная сессия для работы с БД
    async with async_session_maker() as session:
        print('--- Заполнение базы ---')

        # 1. Проверка на наличие ролей (т.к если они есть, значит сид уже запускался)
        result = await session.execute(select(Role))
        if result.scalars().first():
            print('База уже заполнена')
            return

        # 2. Добавление ролей
        admin_role = Role(role='admin')
        client_role = Role(role='client')
        session.add_all([admin_role, client_role])
        await session.flush() # flush сохраняет данные в бд, чтобы у них появилось ID

        # 3. Добавление пользователя (админ)
        # Пароль: admin123
        hashed_password = pwd_context.hash('admin123')
        admin_user = User(
            email='admin@carrental.ru',
            password_hash=hashed_password,
            role_id=admin_role.id
        )
        session.add(admin_user)
        await session.flush()

        # 4. Добавление стоянки в Москве (с координатами)
        spots_data = [
            {"name": "Парковка у Кремля", "address": "Красная площадь, 1", "lat": 55.7539, "lng": 37.6208},
            {"name": "Парковка Парк Горького", "address": "Крымский Вал, 9", "lat": 55.7298, "lng": 37.6019},
            {"name": "Парковка у МГУ", "address": "Ленинские горы, 1", "lat": 55.7033, "lng": 37.5308},
            {"name": "Парковка Афимолл Сити", "address": "Пресненская наб., 2", "lat": 55.7493, "lng": 37.5406},
            {"name": "Парковка у Белорусского вокзала", "address": "пл. Тверская Застава, 7", "lat": 55.7767, "lng": 37.5805},
        ]

        spots = []
        for data in spots_data:
            spot = ParkingSpot(**data)
            spots.append(spot)
        session.add_all(spots)
        await session.flush()

        # 5. Добавление машин
        cars_data = [
            {"brand": "Toyota", "model": "Camry", "plate_number": "А111АА77", "price_per_day": 3500.0, "parking_spot_id": spots[0].id},
            {"brand": "Kia", "model": "Rio", "plate_number": "В222ВВ77", "price_per_day": 2000.0, "parking_spot_id": spots[1].id},
            {"brand": "Hyundai", "model": "Solaris", "plate_number": "С333СС77", "price_per_day": 1800.0, "parking_spot_id": spots[2].id},
            {"brand": "BMW", "model": "X5", "plate_number": "Е444ЕЕ77", "price_per_day": 6000.0, "parking_spot_id": spots[3].id},
            {"brand": "Mercedes", "model": "E-Class", "plate_number": "К555КК77", "price_per_day": 5500.0, "parking_spot_id": spots[4].id},
        ]

        cars = []
        for data in cars_data:
            car = Car(**data)
            cars.append(car)
        session.add_all(cars)

        # 6. Сохранение данных в базу
        await session.commit()
        print('--- База успешно заполнена ---')

if __name__ == "__main__":
    # Запуск асинхронной функции
    asyncio.run(seed_data())
