"""Add clearly labeled synthetic records for local testing only."""
import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from sqlalchemy import select
from app.core.database import Base, SessionLocal, engine
from app.models import Scholarship

DEMO = [
    dict(name="Northbridge Global Scholars Award (DEMO)", provider="Northbridge University (Fictional)", host_country="Germany", degree_levels=["Master's", "PhD"], eligible_nationalities=["Pakistan", "India", "Bangladesh"], eligible_fields=["Computer Science", "Artificial Intelligence", "Engineering"], min_cgpa=3.0, accepted_english_tests=["IELTS", "TOEFL"], min_english_score=6.5, funding_coverage="fully_funded", funding_details="Synthetic example only. Illustrative funding fields are for interface testing, not a real award.", deadline="2027-10-31", required_documents=["Academic transcript (example)", "CV (example)", "Statement of purpose (example)", "References (example)"], application_procedure="Demonstration record. Replace with verified official instructions before publication.", application_url="https://example.org/demo-application", official_source_url="https://example.org/demo-source", status="active", is_verified=False, is_demo=True, manual_review_required=True),
    dict(name="Open Horizons Research Fellowship (DEMO)", provider="Open Horizons Institute (Fictional)", host_country="United Kingdom", degree_levels=["PhD", "Postgraduate"], eligible_nationalities=["Pakistan"], eligible_fields=["Computer Science", "Data Science", "Public Policy"], min_cgpa=3.3, accepted_english_tests=["IELTS"], min_english_score=7.0, funding_coverage="partially_funded", funding_details="Synthetic example only. No actual funding offer exists.", deadline="2027-06-30", required_documents=["Research proposal (example)", "CV (example)", "Academic references (example)"], application_procedure="Demonstration record only.", application_url="https://example.org/demo-application-2", official_source_url="https://example.org/demo-source-2", status="active", is_verified=False, is_demo=True, manual_review_required=True),
    dict(name="Future Makers Undergraduate Grant (DEMO)", provider="Future Makers Foundation (Fictional)", host_country="Japan", degree_levels=["Bachelor's", "Undergraduate"], eligible_nationalities=["Pakistan", "Nepal", "Sri Lanka"], eligible_fields=["Engineering", "Computer Science", "Natural Sciences"], min_cgpa=None, accepted_english_tests=[], min_english_score=None, funding_coverage="tuition_only", funding_details="Synthetic example only. Confirm all conditions from a real official provider before use.", deadline="2027-04-15", required_documents=["School transcript (example)", "Personal statement (example)"], application_procedure="Demonstration record only.", application_url="https://example.org/demo-application-3", official_source_url="https://example.org/demo-source-3", status="active", is_verified=False, is_demo=True, manual_review_required=True),
]
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    added=0
    for row in DEMO:
        row["deadline"] = date.fromisoformat(row["deadline"]) if row.get("deadline") else None
        if not db.scalar(select(Scholarship.id).where(Scholarship.name == row["name"])):
            db.add(Scholarship(**row)); added += 1
    db.commit()
print(f"Added {added} synthetic demo scholarships. They are intentionally unverified.")