from datetime import date, datetime
from pydantic import BaseModel, Field, HttpUrl
from app.schemas.common import ORMModel

class ScholarshipBase(BaseModel):
    name: str = Field(min_length=3, max_length=240)
    provider: str = Field(min_length=2, max_length=240)
    host_country: str = Field(min_length=2, max_length=100)
    degree_levels: list[str] = Field(default_factory=list)
    eligible_nationalities: list[str] = Field(default_factory=list)
    eligible_fields: list[str] = Field(default_factory=list)
    min_cgpa: float | None = Field(default=None, ge=0, le=4.0)
    accepted_english_tests: list[str] = Field(default_factory=list)
    min_english_score: float | None = Field(default=None, ge=0, le=120)
    funding_coverage: str = "unknown"
    funding_details: str | None = None
    opening_date: date | None = None
    deadline: date | None = None
    required_documents: list[str] = Field(default_factory=list)
    application_procedure: str | None = None
    application_url: str | None = None
    official_source_url: str | None = None
    manual_review_required: bool = False

class ScholarshipCreate(ScholarshipBase):
    status: str = "pending"
    is_verified: bool = False
    is_demo: bool = False

class ScholarshipUpdate(ScholarshipBase):
    status: str = "pending"
    is_verified: bool = False
    is_demo: bool = False

class ScholarshipRead(ORMModel):
    id: int
    name: str
    provider: str
    host_country: str
    degree_levels: list[str]
    eligible_nationalities: list[str]
    eligible_fields: list[str]
    min_cgpa: float | None
    accepted_english_tests: list[str]
    min_english_score: float | None
    funding_coverage: str
    funding_details: str | None
    opening_date: date | None
    deadline: date | None
    required_documents: list[str]
    application_procedure: str | None
    application_url: str | None
    official_source_url: str | None
    last_verified_at: datetime | None
    status: str
    is_verified: bool
    is_demo: bool
    manual_review_required: bool