# DimaTech-Ltd Backend

## Docker compose

```bash
# fill src/.env
docker compose -f compose.dev.yml up -d --build
docker compose -f compose.dev.yml exec backend alembic upgrade head
```

## Local without compose

```bash
# start PostgreSQL and fill src/.env
poetry install
poetry run alembic -c src/alembic.ini upgrade head
poetry run uvicorn main:app --app-dir src --reload
```

## Swagger:
API: http://localhost:8000/docs

## Default users

Created by the Alembic migration:

- user: `user@example.com` / `password123`
- admin: `admin@example.com` / `password123`
