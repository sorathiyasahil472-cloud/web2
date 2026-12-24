from contextlib import asynccontextmanager
import logging
import mimetypes

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal, check_db_connection
from app.models.media import Media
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

    @app.get("/uploads/{file_path:path}", include_in_schema=False)
    def serve_uploaded_media(file_path: str):
        """Serve uploaded files from disk OR permanently from PostgreSQL media storage."""
        base_dir = settings.upload_path.resolve()
        candidate = (base_dir / file_path.lstrip("/")).resolve()
        if str(candidate).startswith(str(base_dir)) and candidate.is_file():
            ctype, _ = mimetypes.guess_type(str(candidate))
            return Response(
                content=candidate.read_bytes(),
                media_type=ctype or "application/octet-stream",
                headers={"Cache-Control": "public, max-age=31536000"},
            )
        rel_lookup = f"/uploads/{file_path.lstrip('/')}"
        with SessionLocal() as db:
            media = db.scalar(select(Media).where(Media.file_path == rel_lookup))
            if media and media.binary_data:
                return Response(
                    content=media.binary_data,
                    media_type=media.file_type or "image/jpeg",
                    headers={"Cache-Control": "public, max-age=31536000, immutable"},
                )
        raise HTTPException(status_code=404, detail="Uploaded media file not found.")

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
