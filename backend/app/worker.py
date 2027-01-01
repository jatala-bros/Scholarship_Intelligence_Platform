"""Celery worker and beat schedule for background maintenance tasks.

The API image does not need Celery/Redis to run, so the module degrades
gracefully when ``celery`` is not installed (for example in minimal test
environments). Deploy the worker with an image that installs the full
``requirements.txt``.
"""

import logging
from datetime import date, datetime, time, timedelta

from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.models import Application, Notification, Scholarship

logger = logging.getLogger(__name__)

try:  # pragma: no cover - depends on optional dependency availability
    from celery import Celery
except ImportError:  # pragma: no cover
    Celery = None
    logger.warning(
        "celery is not installed; background deadline reminders are disabled in this process"
    )

DEADLINE_HORIZON_DAYS = 7
CLOSED_STATUSES = ("accepted", "rejected", "withdrawn")


def _build_celery_app():
    if Celery is None:
        return None
    app = Celery(
        "scholarship_platform",
        broker=settings.redis_url,
        backend=settings.redis_url,
    )
    app.conf.beat_schedule = {
        "deadline-reminders-daily": {
            "task": "app.worker.create_deadline_reminders",
            "schedule": 86400.0,
        }
    }
    app.conf.timezone = "UTC"
    return app


celery_app = _build_celery_app()


def _celery_task(name: str):
    """Register a Celery task, or fall back to a plain function decorator."""
    if celery_app is not None:
        return celery_app.task(name=name)

    def decorator(func):
        func.name = name
        # Mirror the minimal callable interface Celery tasks expose.
        func.delay = func
        func.apply_async = lambda *_, **__: func()
        return func

    return decorator


@_celery_task("app.worker.create_deadline_reminders")
def create_deadline_reminders():
    """Expire stale scholarships and notify students about upcoming deadlines."""
    today = date.today()
    horizon = today + timedelta(days=DEADLINE_HORIZON_DAYS)
    created = 0
    expired = 0
    with SessionLocal() as db:
        stale = db.scalars(
            select(Scholarship).where(
                Scholarship.status == "active",
                Scholarship.deadline.is_not(None),
                Scholarship.deadline < today,
            )
        ).all()
        for scholarship in stale:
            scholarship.status = "expired"
            expired += 1

        rows = db.scalars(
            select(Application).where(
                Application.personal_deadline.is_not(None),
                Application.personal_deadline >= today,
                Application.personal_deadline <= horizon,
                Application.status.notin_(CLOSED_STATUSES),
            )
        ).all()
        day_start = datetime.combine(today, time.min)
        for item in rows:
            title = f"Upcoming deadline: {item.scholarship.name}"
            exists = db.scalar(
                select(Notification.id).where(
                    Notification.user_id == item.user_id,
                    Notification.title == title,
                    Notification.created_at >= day_start,
                )
            )
            if not exists:
                db.add(
                    Notification(
                        user_id=item.user_id,
                        title=title,
                        message=f"Your personal deadline is {item.personal_deadline.isoformat()}.",
                        kind="deadline",
                    )
                )
                created += 1
        db.commit()
    logger.info("Deadline reminders: %s created, %s scholarships expired", created, expired)
    return {"created": created, "expired": expired}
