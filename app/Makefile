lint:
	black .
	isort .

build:
	docker compose build

start_docker:
	docker compose up

start_web:
	PYTHONPATH=. venv/bin/python3.11 src/app.py