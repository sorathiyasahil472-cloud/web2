# Ahmedabad & Gujarat Pulse — FastAPI & PostgreSQL Backend

Production REST API backend for **Ahmedabad & Gujarat Pulse** built with Python, FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, and JWT authentication.

## Project Structure

- `app/main.py` — FastAPI application, CORS, rate limiting, exception handlers, static `/uploads`, and `/api/v1` router mounting.
- `app/core/` — Settings (`config.py`), password & JWT helpers (`security.py`), SQLAlchemy engine & Base (`database.py`), RBAC guards (`dependencies.py`), idempotent catalog seeder (`seed.py`).
- `app/models/` — Normalized PostgreSQL ORM models (`users`, `roles`, `articles`, `article_translations`, `article_views`, `categories`, `locations`, `tags`, `article_tags`, `events`, `businesses`, `bookmarks`, `notifications`, `advertisements`, `media`, `newsletter_subscribers`).
- `app/schemas/`, `app/repositories/`, `app/services/`, `app/routers/` — Layered separation of validation, SQL queries, business logic, and HTTP endpoints.
- `app/tests/` — Automated Pytest suite covering auth, RBAC, articles, categories, events, full-text search, bookmarks, media uploads, and analytics.

## Database Setup & Migrations

1. Create PostgreSQL databases:
   ```sql
   CREATE DATABASE ahmedabad_gujarat_pulse;
   CREATE DATABASE ahmedabad_gujarat_pulse_test;
   ```
2. Copy `.env.example` to `.env` and configure `DATABASE_URL`, `TEST_DATABASE_URL`, and strong random JWT secrets.
3. Run Alembic migrations and seed data:
   ```bash
   .\.venv\Scripts\activate
   alembic upgrade head
   python -m app.core.seed
   ```
4. Start the API server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   Swagger UI: `http://localhost:8000/docs`

## Testing

```bash
pytest -v
```
