from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.config import settings
from app.database import engine
from app.models import Base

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

@app.get('/health')
async def health():
    return {'status': 'ok', 'database_url_set': bool(settings.DATABASE_URL)}