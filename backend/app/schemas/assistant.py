from typing import Literal
from pydantic import BaseModel, Field

class DraftRequest(BaseModel):
    scholarship_id: int
    document_type: Literal["statement_of_purpose", "motivation_letter", "email", "cv_bullets"]
    student_notes: str = Field(default="", max_length=12000)
    existing_text: str = Field(default="", max_length=20000)
    consent_to_external_ai: bool = False

class DraftResponse(BaseModel):
    content: str
    provider: str
    warnings: list[str]