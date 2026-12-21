from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.database.connection import check_db_connection
from app.middleware.error_handler import register_exception_handlers
from app.middleware.rate_limit import RateLimitMiddleware
from app.routers import (
    addresses,
    admin,
    admin_portal,
    auth,
    brands,
    cart,
    categories,
    coupons,
    orders,
    payments,
    products,
    reviews,
    uploads,
    users,
    wishlist,
)

settings = get_settings()
logger = setup_logging(debug=settings.DEBUG)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.APP_ENV)
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="Production REST API for THE DRIP VAULT multi-brand luxury streetwear & fashion e-commerce platform.",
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

    api_prefix = settings.API_V1_PREFIX
    for router_module in (
        auth,
        users,
        addresses,
        brands,
        categories,
        products,
        cart,
        wishlist,
        orders,
        payments,
        reviews,
        coupons,
        admin,
        uploads,
    ):
        app.include_router(router_module.router, prefix=api_prefix)

    app.include_router(admin_portal.router)

    @app.get("/", tags=["Root"])
    def root():
        return {
            "service": settings.APP_NAME,
            "status": "ok",
            "docs": "/docs",
            "health": "/health",
            "api_v1": api_prefix,
        }

    @app.get("/health", tags=["Health"])
    def health_check():
        db_ok = False
        try:
            db_ok = check_db_connection()
        except Exception as exc:
            logger.warning("Health check database probe failed: %s", exc)
        return {
            "status": "ok" if db_ok else "degraded",
            "database": "connected" if db_ok else "unreachable",
            "service": settings.APP_NAME,
        }

    return app


app = create_app()
