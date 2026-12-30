from datetime import date, datetime
from pydantic import BaseModel, Field
from app.schemas.common import ORMModel
from app.schemas.scholarship import ScholarshipRead

STATUSES = {"saved", "planning", "preparing_documents", "applied", "interview", "accepted", "rejected", "withdrawn"}

class ApplicationCreate(BaseModel):
    scholarship_id: int
    status: str = "saved"
    personal_deadline: date | None = None
    notes: str | None = Field(default=None, max_length=10000)

class ApplicationUpdate(BaseModel):
    status: str | None = None
    personal_deadline: date | None = None
    submitted_at: date | None = None
    notes: str | None = Field(default=None, max_length=10000)

class ApplicationRead(ORMModel):
    id: int
    scholarship_id: int
    status: str
    personal_deadline: date | None
    submitted_at: date | None
    notes: str | None
    created_at: datetime
    scholarship: ScholarshipRead

class NotificationRead(ORMModel):
    id: int
    title: str
    message: str
    kind: str
    is_read: bool
    created_at: datetime