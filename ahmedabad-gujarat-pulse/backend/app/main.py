from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.database import check_db_connection
from app.middleware.error_handler import register_exception_handlers
from app.middleware.rate_limit import RateLimitMiddleware
from app.services.scheduler_service import start_news_scheduler, stop_news_scheduler
from app.routers import (
    admin,
    admin_portal,
    advertisements,
    analytics,
    articles,
    auth,
    automation,
    bookmarks,
    businesses,
    categories,
    events,
    locations,
    media,
    newsletter,
    notifications,
    traffic,
    users,
    weather,
)

settings = get_settings()
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("ahmedabad_gujarat_pulse")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.APP_ENV)
    start_news_scheduler()
    try:
        yield
    finally:
        stop_news_scheduler()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="Production FastAPI + PostgreSQL backend for Ahmedabad & Gujarat Pulse.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RateLimitMiddleware)
    register_exception_handlers(app)

    settings.upload_path.mkdir(parents=True, exist_ok=True)
    app.mount(
        "/uploads",
        StaticFiles(directory=str(settings.upload_path)),
        name="uploads",
    )

    prefix = settings.API_V1_PREFIX
    for router_mod in (
        auth,
        users,
        articles,
        categories,
        locations,
        events,
        businesses,
        bookmarks,
        notifications,
        media,
        advertisements,
        admin,
        analytics,
        automation,
        weather,
        traffic,
        newsletter,
    ):
        app.include_router(router_mod.router, prefix=prefix)

    app.include_router(admin_portal.router)

    @app.get("/", tags=["Root"])
    def root():
        return {
            "service": settings.APP_NAME,
            "status": "ok",
            "docs": "/docs",
            "health": "/health",
            "api_v1": prefix,
        }

    @app.get("/health", tags=["Health"])
    def health():
        db_ok = False
        try:
            db_ok = check_db_connection()
        except Exception as exc:
            logger.warning("Health probe failed: %s", exc)
        return {
            "status": "ok" if db_ok else "degraded",
            "database": "connected" if db_ok else "unreachable",
            "service": settings.APP_NAME,
        }

    return app


app = create_app()
