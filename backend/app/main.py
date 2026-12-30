import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, engine
from app import models  # noqa: F401
from app.api import admin, applications, assistant, auth, dashboard, eligibility, notifications, profile, scholarships

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(name)s %(message)s")
@asynccontextmanager
async def lifespan(application: FastAPI):
    if settings.app_env == "production":
        if settings.secret_key == "development-only-change-this-secret-key-before-deploying":
            raise RuntimeError("SECRET_KEY must be set to a secure random value in production")
        if settings.require_email_verification and (not settings.smtp_host or not settings.smtp_from_email):
            raise RuntimeError("SMTP_HOST and SMTP_FROM_EMAIL are required when production email verification is enabled")
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title=settings.app_name, version="1.0.0", description="Scholarship discovery, deterministic eligibility assessments, application tracking, and AI-assisted drafting.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

for router in [auth.router, profile.router, scholarships.router, eligibility.router, applications.router, notifications.router, assistant.router, admin.router, dashboard.router]:
    app.include_router(router, prefix=settings.api_v1_prefix)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "scholarship-intelligence-platform-api"}