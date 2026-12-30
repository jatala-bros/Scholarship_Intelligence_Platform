from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Application, Scholarship, User
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationUpdate, STATUSES

router = APIRouter(prefix="/applications", tags=["Application tracker"])

@router.get("", response_model=list[ApplicationRead])
def list_applications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Application).options(joinedload(Application.scholarship)).where(Application.user_id == user.id).order_by(Application.updated_at.desc())).unique().all()

@router.post("", response_model=ApplicationRead, status_code=201)
def create_application(payload: ApplicationCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.status not in STATUSES: raise HTTPException(422, "Invalid application status")
    scholarship = db.get(Scholarship, payload.scholarship_id)
    if not scholarship or (not scholarship.is_verified and not scholarship.is_demo): raise HTTPException(404, "Scholarship not found")
    existing = db.scalar(select(Application).where(Application.user_id == user.id, Application.scholarship_id == payload.scholarship_id))
    if existing: raise HTTPException(409, "This scholarship is already in your tracker")
    item = Application(user_id=user.id, **payload.model_dump()); db.add(item); db.commit()
    return db.scalar(select(Application).options(joinedload(Application.scholarship)).where(Application.id == item.id))

@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(application_id: int, payload: ApplicationUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Application).where(Application.id == application_id, Application.user_id == user.id))
    if not item: raise HTTPException(404, "Application not found")
    data = payload.model_dump(exclude_unset=True)
    if data.get("status") and data["status"] not in STATUSES: raise HTTPException(422, "Invalid application status")
    for key, value in data.items(): setattr(item, key, value)
    db.commit()
    return db.scalar(select(Application).options(joinedload(Application.scholarship)).where(Application.id == item.id))

@router.delete("/{application_id}")
def delete_application(application_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Application).where(Application.id == application_id, Application.user_id == user.id))
    if not item: raise HTTPException(404, "Application not found")
    db.delete(item); db.commit(); return {"message": "Application removed"}