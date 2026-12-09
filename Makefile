PROJECT_PATHS = ./app
APP_SERVICE ?= backend

############ LINTING TOOLS ###############
format:
	.venv/bin/black $(PROJECT_PATHS)
	.venv/bin/isort $(PROJECT_PATHS)

format-frontend:
	cd app_frontend && npm run format

lint:
	- .venv/bin/flake8 $(PROJECT_PATHS)
	- .venv/bin/black $(PROJECT_PATHS) --check
	- .venv/bin/isort $(PROJECT_PATHS) --check-only
	- .venv/bin/python -m pylint $(PROJECT_PATHS)

############ LOCAL ###############
venv:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt -r requirements-dev.txt

env:
	test -f .env || cp .env.template .env

run:
	.venv/bin/uvicorn app.main:app --reload --port $${SERVICE_PORT:-8000}

run-frontend:
	cd app_frontend && npm start

install-frontend:
	cd app_frontend && npm install --legacy-peer-deps

test:
	.venv/bin/pytest

############ DOCKER ###############
dev:
	docker compose up --build

rebuild-frontend:
	docker compose build frontend
	docker compose up -d frontend

start:
	docker compose up -d

build:
	docker compose build

down:
	docker compose down

restart:
	docker compose restart $(APP_SERVICE)

logs:
	docker compose logs -f $(APP_SERVICE)

.PHONY: format format-frontend lint venv env run run-frontend install-frontend test dev rebuild-frontend start build down restart logs
