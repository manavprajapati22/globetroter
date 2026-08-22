def test_login_success(client):
    resp = client.post("/api/auth/login", json={"email": "sarah@globetrotter.io", "password": "traveler123"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == "sarah@globetrotter.io"
    assert data["user"]["first_name"] == "Sarah"

def test_login_invalid_password(client):
    resp = client.post("/api/auth/login", json={"email": "sarah@globetrotter.io", "password": "wrongpassword"})
    assert resp.status_code == 401

def test_register_new_user(client):
    resp = client.post("/api/auth/register", json={
        "email": "elena.rostova@globetrotter.io",
        "password": "securepassword123",
        "first_name": "Elena",
        "last_name": "Rostova",
        "city": "Vienna",
        "country": "Austria",
        "additional_information": "Loves classical music and hiking in the Alps."
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["user"]["email"] == "elena.rostova@globetrotter.io"
    assert data["user"]["city"] == "Vienna"

def test_register_duplicate_email(client):
    resp = client.post("/api/auth/register", json={
        "email": "sarah@globetrotter.io",
        "password": "anotherpassword",
        "first_name": "Sarah",
        "last_name": "Duplicate"
    })
    assert resp.status_code == 400

def test_get_current_user_profile(client, auth_headers_sarah):
    resp = client.get("/api/me", headers=auth_headers_sarah)
    assert resp.status_code == 200
    assert resp.json()["email"] == "sarah@globetrotter.io"

def test_update_profile(client, auth_headers_sarah):
    resp = client.patch("/api/me", json={"city": "Brooklyn", "language": "fr"}, headers=auth_headers_sarah)
    assert resp.status_code == 200
    assert resp.json()["city"] == "Brooklyn"
    assert resp.json()["language"] == "fr"

def test_saved_destinations_toggle(client, auth_headers_sarah):
    # Fetch cities
    cities_resp = client.get("/api/cities", headers=auth_headers_sarah)
    assert cities_resp.status_code == 200
    cities = cities_resp.json()
    assert len(cities) > 0
    target_city = cities[0]["id"]
    
    # Toggle save
    resp1 = client.post(f"/api/me/saved-destinations/{target_city}", headers=auth_headers_sarah)
    assert resp1.status_code == 200
    assert "is_saved" in resp1.json()
