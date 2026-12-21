# THE DRIP VAULT — FastAPI & PostgreSQL Backend

Production REST API backend for **THE DRIP VAULT**, built with Python, FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, and JWT authentication.

## Architecture

- `app/main.py`: FastAPI application, CORS, rate-limiting middleware, global exception handlers, static `/uploads`, and `/api/v1` router mounting.
- `app/core/`: Environment config (`config.py`), bcrypt/JWT/HMAC security (`security.py`), RBAC auth dependencies (`dependencies.py`).
- `app/database/`: PostgreSQL engine & session management (`connection.py`), declarative base (`base.py`), idempotent catalog & role seeder (`seed.py`).
- `app/models/`: All 24 normalized PostgreSQL tables across Users, Brands, Categories, Products/Variants/Inventory, Carts, Wishlists, Orders, Payments, Coupons, Reviews, Notifications, Returns, and Shipping Methods.
- `app/repositories/` & `app/services/`: Separation of SQLAlchemy queries and transactional business logic.
- `app/routers/`: Versioned `/api/v1` endpoints with OpenAPI/Swagger documentation at `/docs`.

## Setup

1. **Create PostgreSQL database (`the_drip_vault`):**
   ```sql
   CREATE DATABASE the_drip_vault;
   CREATE DATABASE the_drip_vault_test;
   ```
2. **Configure environment:**
   Copy `.env.example` to `.env` and set `DATABASE_URL`, `TEST_DATABASE_URL`, and strong random `JWT_SECRET_KEY` / `JWT_REFRESH_SECRET_KEY`.
3. **Install dependencies & run migrations:**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   alembic upgrade head
   python -m app.database.seed
   ```
4. **Run server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   OpenAPI Docs: `http://localhost:8000/docs`

## Testing

```bash
pytest -v
```

## Database Backup Strategy

Schedule automated logical backups using `pg_dump`:
```bash
pg_dump -U postgres -h localhost -F c -f backup_the_drip_vault.dump the_drip_vault
```
Restore with `pg_restore -U postgres -d the_drip_vault backup_the_drip_vault.dump`.
