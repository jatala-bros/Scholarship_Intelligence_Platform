from pydantic import BaseModel, Field
from app.schemas.common import ORMModel

class ProfileUpdate(BaseModel):
    nationality: str | None = Field(default=None, max_length=100)
    residence: str | None = Field(default=None, max_length=100)
    education_level: str | None = Field(default=None, max_length=40)
    current_degree: str | None = Field(default=None, max_length=120)
    university: str | None = Field(default=None, max_length=180)
    cgpa: float | None = Field(default=None, ge=0, le=4.0)
    graduation_year: int | None = Field(default=None, ge=1950, le=2100)
    field_of_study: str | None = Field(default=None, max_length=120)
    english_test: str | None = Field(default=None, max_length=40)
    english_score: float | None = Field(default=None, ge=0, le=120)
    target_degree: str | None = Field(default=None, max_length=40)
    preferred_countries: list[str] = Field(default_factory=list, max_length=30)
    funding_preference: str | None = Field(default=None, max_length=30)
    career_interests: list[str] = Field(default_factory=list, max_length=30)

class ProfileRead(ORMModel):
    id: int
    user_id: int
    nationality: str | None
    residence: str | None
    education_level: str | None
    current_degree: str | None
    university: str | None
    cgpa: float | None
    graduation_year: int | None
    field_of_study: str | None
    english_test: str | None
    english_score: float | None
    target_degree: str | None
    preferred_countries: list[str]
    funding_preference: str | None
    career_interests: list[str]