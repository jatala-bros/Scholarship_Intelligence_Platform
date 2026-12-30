from celery import Celery
from datetime import date, timedelta
from sqlalchemy import select
from app.core.config import settings
from app.core.database import SessionLocal
from app.models import Application, Notification, Scholarship

celery_app = Celery("scholarship_platform", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.beat_schedule = {"deadline-reminders-daily": {"task": "app.worker.create_deadline_reminders", "schedule": 86400.0}}
celery_app.conf.timezone = "UTC"

@celery_app.task(name="app.worker.create_deadline_reminders")
def create_deadline_reminders():
    today = date.today(); horizon = today + timedelta(days=7); created = 0; expired = 0
    with SessionLocal() as db:
        stale = db.scalars(select(Scholarship).where(Scholarship.status == "active", Scholarship.deadline.is_not(None), Scholarship.deadline < today)).all()
        for scholarship in stale:
            scholarship.status = "expired"; expired += 1
        rows = db.scalars(select(Application).where(Application.personal_deadline.is_not(None), Application.personal_deadline >= today, Application.personal_deadline <= horizon, Application.status.notin_(["accepted", "rejected", "withdrawn"]))).all()
        for item in rows:
            title = f"Upcoming deadline: {item.scholarship.name}"
            exists = db.scalar(select(Notification.id).where(Notification.user_id == item.user_id, Notification.title == title, Notification.created_at >= __import__("datetime").datetime.combine(today, __import__("datetime").time.min)))
            if not exists:
                db.add(Notification(user_id=item.user_id, title=title, message=f"Your personal deadline is {item.personal_deadline.isoformat()}.", kind="deadline")); created += 1
        db.commit()
    return {"created": created, "expired": expired}