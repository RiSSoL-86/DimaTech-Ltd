# --- Environment / dependencies ---
install:  ## Install dependencies with Poetry
	poetry install

pre-commit.install:  ## Install git hooks
	poetry run pre-commit install

# --- Docker (FastAPI + Postgres in compose.dev.yml) ---
up:  ## Start backend and database with hot reload
	docker compose -f compose.dev.yml up -d --build

down:  ## Stop and remove containers
	docker compose -f compose.dev.yml down

restart:  ## Restart containers
	docker compose -f compose.dev.yml restart

logs:  ## Follow backend logs
	docker compose -f compose.dev.yml logs -f backend

build:  ## Rebuild images
	docker compose -f compose.dev.yml build

ps:  ## Show container status
	docker compose -f compose.dev.yml ps

shell:  ## Open a shell in the backend container
	docker compose -f compose.dev.yml exec backend bash

# --- Alembic (runs inside the backend container) ---
migrations:  ## Create a migration: make migrations m="init"
	docker compose -f compose.dev.yml exec backend alembic revision --autogenerate -m "$(m)"

migrate:  ## Apply migrations up to head
	docker compose -f compose.dev.yml exec backend alembic upgrade head

downgrade:  ## Roll back one migration
	docker compose -f compose.dev.yml exec backend alembic downgrade -1

# --- Code quality (local through Poetry) ---
lint:  ## Format, lint, and type-check
	poetry run ruff format src/
	poetry run ruff check src/ --fix
	poetry run mypy src/

test:  ## Run tests
	poetry run pytest src/
