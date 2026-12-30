def test_register_verify_login_and_profile(client):
    response = client.post("/api/v1/auth/register", json={"email":"student@example.com", "full_name":"Test Student", "password":"CorrectHorseBattery99!"})
    assert response.status_code == 201
    token = response.json()["development_verification_token"]
    assert client.post("/api/v1/auth/verify-email", json={"token":token}).status_code == 200
    login = client.post("/api/v1/auth/login", json={"email":"student@example.com", "password":"CorrectHorseBattery99!"})
    assert login.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200
    profile = client.put("/api/v1/profile", json={"nationality":"Pakistan", "target_degree":"Master's", "field_of_study":"Computer Science", "cgpa":3.4})
    assert profile.status_code == 200
    assert profile.json()["cgpa"] == 3.4

def test_login_rejects_unverified_account(client):
    client.post("/api/v1/auth/register", json={"email":"verify@example.com", "full_name":"Verify Me", "password":"CorrectHorseBattery99!"})
    response = client.post("/api/v1/auth/login", json={"email":"verify@example.com", "password":"CorrectHorseBattery99!"})
    assert response.status_code == 403