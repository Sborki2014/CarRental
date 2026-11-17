from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.config import settings
from app.database import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    print('--- Проверка подключения к БД ---')
    try:
        async with engine.begin() as conn:
            # Простой запрос с проверкой связи
            await conn.exec_driver_sql('SELECT 1')
        print('--- Подключение прошло успешно ---')
    except Exception as e:
        print('--- ОШИБКА ПОДКЛЮЧЕНИЯ К БД: {e} ---')
        raise e

    yield # Сервер работает

    print('--- Сервер останавливается ---')

app = FastAPI(title='CarRental API', version='0.1.0')

@app.get('/health')
async def health():
    return {'status': 'ok', 'database_url_set': bool(settings.DATABASE_URL)}