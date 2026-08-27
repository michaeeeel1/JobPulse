.PHONY: up down test migrate api worker
up:
	docker compose up --build

down:
	docker compose down

test:
	pytest -q

migrate:
	alembic upgrade head

api:
	uvicorn app.main:app --reload

worker:
	rq worker --url redis://localhost:6379/0 jobpulse
