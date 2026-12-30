def test_public_list_hides_unverified_non_demo(client, db_session):
    from app.models import Scholarship
    db = db_session
    db.add_all([
            Scholarship(name="Public Demo", provider="Example Org", host_country="Pakistan", status="active", is_demo=True, is_verified=False),
            Scholarship(name="Hidden Pending", provider="Private Org", host_country="Germany", status="pending", is_demo=False, is_verified=False),
    ]); db.commit()
    response = client.get("/api/v1/scholarships")
    assert response.status_code == 200
    names = [item["name"] for item in response.json()["items"]]
    assert "Public Demo" in names
    assert "Hidden Pending" not in names