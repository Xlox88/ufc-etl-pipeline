.PHONY: run test up down

up:
	docker compose up -d

down:
	docker compose down

run:
	python -m src.main

test:
	pytest tests/ -v