"""Ensure the target PostgreSQL database exists before running Alembic migrations."""

from urllib.parse import urlparse, urlunparse
import psycopg

from app.core.config import get_settings


def ensure_database_exists() -> None:
    settings = get_settings()
    raw_url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
    parsed = urlparse(raw_url)
    target_db = parsed.path.lstrip("/") or "ahmedabad_gujarat_pulse"

    try:
        with psycopg.connect(raw_url, connect_timeout=10) as conn:
            conn.execute("SELECT 1")
        return
    except psycopg.OperationalError:
        pass

    admin_url = urlunparse(parsed._replace(path="/the_drip_vault"))
    with psycopg.connect(admin_url, autocommit=True, connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
            if not cur.fetchone():
                cur.execute(f'CREATE DATABASE "{target_db}"')
                print(f"Created PostgreSQL database '{target_db}'.")


if __name__ == "__main__":
    ensure_database_exists()
