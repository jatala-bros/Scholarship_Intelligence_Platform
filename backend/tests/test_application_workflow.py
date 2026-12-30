from datetime import date, timedelta
from app.models import Scholarship, User, StudentProfile
from app.core.security import hash_password, create_access_token

def test_student_can_save_and_track_own_opportunity(client, db_session):
    user = User(email="owner@example.com", full_name="Owner Student", password_hash=hash_password("StrongPassword-123!"), is_email_verified=True)
    db_session.add(user); db_session.flush(); db_session.add(StudentProfile(user_id=user.id))
    scholarship = Scholarship(name="Tracking Demo", provider="Example", host_country="Germany", degree_levels=["Master's"], eligible_nationalities=["Pakistan"], eligible_fields=["Computer Science"], funding_coverage="fully_funded", deadline=date.today()+timedelta(days=90), status="active", is_demo=True, is_verified=False, manual_review_required=True)
    db_session.add(scholarship); db_session.commit(); db_session.refresh(user); db_session.refresh(scholarship)
    client.cookies.set("sip_access", create_access_token(user.id))
    saved = client.post(f"/api/v1/scholarships/{scholarship.id}/save")
    assert saved.status_code == 200
    saved_list = client.get("/api/v1/scholarships/saved/list")
    assert saved_list.status_code == 200 and saved_list.json()[0]["id"] == scholarship.id
    created = client.post("/api/v1/applications", json={"scholarship_id":scholarship.id,"status":"planning","notes":"Collect references"})
    assert created.status_code == 201
    app_id = created.json()["id"]
    changed = client.patch(f"/api/v1/applications/{app_id}", json={"status":"preparing_documents"})
    assert changed.status_code == 200 and changed.json()["status"] == "preparing_documents"

def test_student_cannot_use_admin_endpoints(client, db_session):
    user = User(email="student2@example.com", full_name="Student Two", password_hash=hash_password("StrongPassword-123!"), is_email_verified=True)
    db_session.add(user); db_session.commit(); db_session.refresh(user)
    client.cookies.set("sip_access", create_access_token(user.id))
    assert client.get("/api/v1/admin/stats").status_code == 403
    assert client.get("/api/v1/admin/scholarships").status_code == 403