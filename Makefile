.PHONY: start stop lohs seed reset test

# Запуск всего проекта
start:
	docker compose up -d --build
	@echo "Проект запущен. Бэкенд http://127.0.0.1:8000/docs"


# Остановка проекта
stop:
	docker compose down


# Просмотр логов бэкенда
logs:
	docker compose logs -f backend



# Заполнение базы тестовыми данными
seed:
	docker compose exec backend python seed.py



# Полный сброс базы
reset:
	docker compose down -v
	docker compose up -d --build
	@echo "База данных сброшена"