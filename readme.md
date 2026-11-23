# Запуск проекта (пошагово)

### 1. Запуск базы данных (Docker)
docker compose up -d

### 2. Установка и настройка виртуального окружения (Python)
python -m venv .venv
pip install -r requirements.txt

### 3. Активация виртуального окружения (Python)
.venv\Scripts\activate - WINDOWS
source .venv/bin/activate - Mac/Linux:

### 4. Запуск сервера FastAPI
uvicorn app.main:app --reload


# Остановка проекта
* Остановить сервер: CTRL + C в терминале uvicorn
* Остановить БД (данные сохранятся): docker compose down


# Снести всю базу и создать её с нуля (пересоздание контейнера Docker)
docker compose down -v
docker compose up -d