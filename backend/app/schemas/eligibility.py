from pydantic import BaseModel

class EligibilityCheckRequest(BaseModel):
    scholarship_id: int

class CriterionResult(BaseModel):
    criterion: str
    result: str
    expected: str | None = None
    actual: str | None = None
    explanation: str

class EligibilityReport(BaseModel):
    status: str
    summary: str
    satisfied: list[CriterionResult]
    unmet: list[CriterionResult]
    missing_information: list[CriterionResult]
    manual_review_required: bool = False