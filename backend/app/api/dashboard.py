from datetime import date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Application, Scholarship, SavedScholarship, StudentProfile, User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    saved = db.scalar(select(func.count(SavedScholarship.id)).where(SavedScholarship.user_id == user.id)) or 0
    apps = db.scalars(select(Application).where(Application.user_id == user.id)).all()
    profile = db.query(StudentProfile).filter_by(user_id=user.id).first()
    completed = sum(bool(getattr(profile, field)) for field in ["nationality", "target_degree", "field_of_study", "university", "cgpa"]) if profile else 0
    total = db.scalar(select(func.count(Scholarship.id)).where((Scholarship.is_verified.is_(True)) | (Scholarship.is_demo.is_(True)), Scholarship.status == "active", (Scholarship.deadline.is_(None)) | (Scholarship.deadline >= date.today()))) or 0
    upcoming = db.scalars(select(Scholarship).join(Application, Application.scholarship_id == Scholarship.id).where(Application.user_id == user.id, Scholarship.deadline >= date.today()).order_by(Scholarship.deadline.asc()).limit(5)).all()
    recent = db.scalars(select(Scholarship).where((Scholarship.is_verified.is_(True)) | (Scholarship.is_demo.is_(True)), Scholarship.status == "active").order_by(Scholarship.created_at.desc()).limit(5)).all()
    return {"matching_opportunities": total, "saved_scholarships": saved, "active_applications": sum(1 for a in apps if a.status not in {"accepted", "rejected", "withdrawn"}), "upcoming_deadlines": [{"id": s.id, "name": s.name, "deadline": s.deadline.isoformat() if s.deadline else None} for s in upcoming], "recent_opportunities": [{"id": s.id, "name": s.name, "provider": s.provider, "country": s.host_country, "deadline": s.deadline.isoformat() if s.deadline else None, "is_demo": s.is_demo} for s in recent], "profile_completion": round(completed / 5 * 100) if profile else 0, "application_count": len(apps)}