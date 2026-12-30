from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select, func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models import SavedScholarship, Scholarship, User
from app.schemas.scholarship import ScholarshipCreate, ScholarshipRead, ScholarshipUpdate

router = APIRouter(prefix="/scholarships", tags=["Scholarships"])

@router.get("", response_model=dict)
def list_scholarships(q: str | None = None, country: str | None = None, degree: str | None = None, field: str | None = None, nationality: str | None = None, provider: str | None = None, funding: str | None = None, deadline_before: date | None = None, status_filter: str = "active", page: int = Query(1, ge=1), page_size: int = Query(12, ge=1, le=100), sort: str = "deadline", db: Session = Depends(get_db)):
    stmt = select(Scholarship).where(or_(Scholarship.is_verified.is_(True), Scholarship.is_demo.is_(True)))
    if q:
        like = f"%{q.strip()}%"; stmt = stmt.where(or_(Scholarship.name.ilike(like), Scholarship.provider.ilike(like), Scholarship.host_country.ilike(like)))
    if country: stmt = stmt.where(Scholarship.host_country.ilike(f"%{country}%"))
    if degree: stmt = stmt.where(Scholarship.degree_levels.cast(__import__("sqlalchemy").String).ilike(f"%{degree}%"))
    if field: stmt = stmt.where(Scholarship.eligible_fields.cast(__import__("sqlalchemy").String).ilike(f"%{field}%"))
    if nationality: stmt = stmt.where(Scholarship.eligible_nationalities.cast(__import__("sqlalchemy").String).ilike(f"%{nationality}%"))
    if provider: stmt = stmt.where(Scholarship.provider.ilike(f"%{provider}%"))
    if funding: stmt = stmt.where(Scholarship.funding_coverage == funding)
    if deadline_before: stmt = stmt.where(or_(Scholarship.deadline.is_(None), Scholarship.deadline <= deadline_before))
    if status_filter == "active":
        stmt = stmt.where(Scholarship.status == "active", or_(Scholarship.deadline.is_(None), Scholarship.deadline >= date.today()))
    elif status_filter == "expired":
        stmt = stmt.where(or_(Scholarship.status == "expired", (Scholarship.status == "active") & (Scholarship.deadline < date.today())))
    elif status_filter != "all":
        stmt = stmt.where(Scholarship.status == status_filter)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    if sort == "newest": stmt = stmt.order_by(Scholarship.created_at.desc())
    elif sort == "name": stmt = stmt.order_by(Scholarship.name.asc())
    else: stmt = stmt.order_by(Scholarship.deadline.is_(None), Scholarship.deadline.asc())
    items = db.scalars(stmt.offset((page-1)*page_size).limit(page_size)).all()
    return {"items": [ScholarshipRead.model_validate(x).model_dump(mode="json") for x in items], "total": total, "page": page, "page_size": page_size, "pages": (total + page_size - 1)//page_size}

@router.get("/saved/list", response_model=list[ScholarshipRead])
def saved_scholarships(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Scholarship).join(SavedScholarship).where(SavedScholarship.user_id == user.id).order_by(SavedScholarship.created_at.desc())).all()

@router.get("/{scholarship_id}", response_model=ScholarshipRead)
def scholarship_detail(scholarship_id: int, db: Session = Depends(get_db)):
    item = db.get(Scholarship, scholarship_id)
    if not item or (not item.is_verified and not item.is_demo): raise HTTPException(404, "Scholarship not found")
    return item

@router.post("", response_model=ScholarshipRead, status_code=201)
def create_scholarship(payload: ScholarshipCreate, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    item = Scholarship(**payload.model_dump())
    if item.is_verified and not item.official_source_url:
        raise HTTPException(422, "An official source URL is required before verification")
    if item.is_verified:
        item.last_verified_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
        item.status = "active"
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.put("/{scholarship_id}", response_model=ScholarshipRead)
def update_scholarship(scholarship_id: int, payload: ScholarshipUpdate, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    item = db.get(Scholarship, scholarship_id)
    if not item: raise HTTPException(404, "Scholarship not found")
    data = payload.model_dump()
    if payload.is_verified and not payload.official_source_url:
        raise HTTPException(422, "An official source URL is required before verification")
    was_verified = item.is_verified
    for key, value in data.items(): setattr(item, key, value)
    if item.is_verified and (not was_verified or not item.last_verified_at):
        from datetime import datetime, timezone
        item.last_verified_at = datetime.now(timezone.utc)
    if not item.is_verified and item.status == "active": item.status = "pending"
    db.commit(); db.refresh(item)
    return item

@router.delete("/{scholarship_id}")
def archive_scholarship(scholarship_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    item = db.get(Scholarship, scholarship_id)
    if not item: raise HTTPException(404, "Scholarship not found")
    item.status = "archived"; db.commit()
    return {"message": "Scholarship archived"}

@router.post("/{scholarship_id}/save")
def save_scholarship(scholarship_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.get(Scholarship, scholarship_id)
    if not item or (not item.is_verified and not item.is_demo): raise HTTPException(404, "Scholarship not found")
    saved = db.query(SavedScholarship).filter_by(user_id=user.id, scholarship_id=item.id).first()
    if not saved: db.add(SavedScholarship(user_id=user.id, scholarship_id=item.id)); db.commit()
    return {"message": "Scholarship saved"}

@router.delete("/{scholarship_id}/save")
def unsave_scholarship(scholarship_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(SavedScholarship).filter_by(user_id=user.id, scholarship_id=scholarship_id).delete(); db.commit()
    return {"message": "Scholarship removed from saved list"}
