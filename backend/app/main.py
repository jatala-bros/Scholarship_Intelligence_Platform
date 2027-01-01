"""Scholarship Intelligence Platform — FastAPI application entrypoint."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app import models  # noqa: F401  (ensure all ORM tables are registered)
from app.api import (
    admin,
    applications,
    assistant,
    auth,
    dashboard,
    eligibility,
    notifications,
    profile,
    scholarships,
)
from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Validate production configuration and initialise the database schema."""
    if settings.app_env == "production":
        if settings.secret_key == "development-only-change-this-secret-key-before-deploying":
            raise RuntimeError("SECRET_KEY must be set to a secure random value in production")
        if settings.require_email_verification and (not settings.smtp_host or not settings.smtp_from_email):
            raise RuntimeError("SMTP_HOST and SMTP_FROM_EMAIL are required when production email verification is enabled")
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema ensured (auto_create_tables is enabled)")
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Scholarship discovery, deterministic eligibility assessments, "
        "application tracking, and AI-assisted drafting."
    ),
    lifespan=lifespan,
    # Never expose interactive API docs in production.
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

register_exception_handlers(app)

_ROUTERS = (
    auth.router,
    profile.router,
    scholarships.router,
    eligibility.router,
    applications.router,
    notifications.router,
    assistant.router,
    admin.router,
    dashboard.router,
)
for router in _ROUTERS:
    app.include_router(router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["Health"])
def health():
    """Liveness/readiness probe that also verifies database connectivity."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database = "up"
    except Exception:  # pragma: no cover - depends on infrastructure state
        logger.exception("Health check: database connection failed")
        database = "down"
    return {
        "status": "ok" if database == "up" else "degraded",
        "service": "scholarship-intelligence-platform-api",
        "version": app.version,
        "database": database,
    }
