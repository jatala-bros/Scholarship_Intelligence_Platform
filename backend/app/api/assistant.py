from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Scholarship, StudentProfile, User
from app.schemas.assistant import DraftRequest, DraftResponse
from app.services.assistant import create_draft

router = APIRouter(prefix="/assistant", tags=["AI application assistant"])

@router.post("/draft", response_model=DraftResponse)
async def draft(payload: DraftRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scholarship = db.get(Scholarship, payload.scholarship_id)
    if not scholarship or (not scholarship.is_verified and not scholarship.is_demo): raise HTTPException(404, "Scholarship not found")
    profile = db.query(StudentProfile).filter_by(user_id=user.id).first()
    content, provider, warnings = await create_draft(user, profile, scholarship, payload.document_type, payload.student_notes, payload.existing_text, payload.consent_to_external_ai)
    return DraftResponse(content=content, provider=provider, warnings=warnings)