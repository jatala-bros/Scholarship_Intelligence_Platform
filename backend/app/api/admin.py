from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models import Application, Scholarship, User
from app.schemas.auth import UserRead
from app.schemas.scholarship import ScholarshipRead

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/stats")
def stats(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return {"users": db.scalar(select(func.count(User.id))) or 0, "scholarships": db.scalar(select(func.count(Scholarship.id))) or 0, "verified_scholarships": db.scalar(select(func.count(Scholarship.id)).where(Scholarship.is_verified.is_(True))) or 0, "pending_scholarships": db.scalar(select(func.count(Scholarship.id)).where(Scholarship.status == "pending")) or 0, "applications": db.scalar(select(func.count(Application.id))) or 0}

@router.get("/users", response_model=list[UserRead])
def users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.created_at.desc()).limit(250)).all()

@router.patch("/users/{user_id}/active")
def set_user_active(user_id: int, active: bool, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user: return {"message": "User not found"}
    if user.id == admin.id and not active: return {"message": "You cannot disable your own administrator account"}
    user.is_active = active; db.commit(); return {"message": "User updated", "is_active": user.is_active}

@router.get("/scholarships", response_model=list[ScholarshipRead])
def all_scholarships(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.scalars(select(Scholarship).order_by(Scholarship.created_at.desc()).limit(500)).all()