from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Scholarship, StudentProfile, User
from app.schemas.eligibility import EligibilityCheckRequest, EligibilityReport
from app.services.eligibility import assess_eligibility

router = APIRouter(prefix="/eligibility", tags=["Eligibility"])

@router.post("/assess", response_model=EligibilityReport)
def assess(payload: EligibilityCheckRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scholarship = db.get(Scholarship, payload.scholarship_id)
    if not scholarship or (not scholarship.is_verified and not scholarship.is_demo): raise HTTPException(404, "Scholarship not found")
    profile = db.query(StudentProfile).filter_by(user_id=user.id).first()
    return assess_eligibility(profile, scholarship)