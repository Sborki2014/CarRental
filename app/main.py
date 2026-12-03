from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine
from app.models import Base
from app.routers import auth, cars, spots, bookings, users 

from app.models import role, user, parking_spot, car, booking

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("--- Создаем таблицы в базе данных ---")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("--- Таблицы успешно созданы! ---")
    yield
    print("--- Сервер останавливается ---")

app = FastAPI(title='CarRental API', version='0.1.0', lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешаем всем (для разработки)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение маршрутизаторов
app.include_router(auth.router)
app.include_router(cars.router)
app.include_router(spots.router)
app.include_router(bookings.router)
app.include_router(users.router)

@app.get('/health')
async def health():
    return {'status': 'ok', 'database_url_set': bool(settings.DATABASE_URL)}