def test_list_user_trips(client, auth_headers_sarah):
    resp = client.get("/api/trips", headers=auth_headers_sarah)
    assert resp.status_code == 200
    trips = resp.json()
    assert isinstance(trips, list)
    assert len(trips) >= 1
    trip_names = [t["name"] for t in trips]
    assert any("Grand Japan Discovery" in name for name in trip_names)

def test_create_trip_success(client, auth_headers_sarah):
    resp = client.post("/api/trips", json={
        "name": "Nordic Aurora Expedition",
        "description": "Chasing the northern lights in Iceland.",
        "start_date": "2026-11-01",
        "end_date": "2026-11-07",
        "currency": "USD",
        "budget_threshold": 2500.0
    }, headers=auth_headers_sarah)
    assert resp.status_code == 201
    trip = resp.json()
    assert trip["name"] == "Nordic Aurora Expedition"
    assert trip["start_date"] == "2026-11-01"

def test_create_trip_invalid_dates(client, auth_headers_sarah):
    # End date precedes start date
    resp = client.post("/api/trips", json={
        "name": "Invalid Trip",
        "start_date": "2026-11-10",
        "end_date": "2026-11-05"
    }, headers=auth_headers_sarah)
    assert resp.status_code == 400

def test_trip_detail_and_isolation(client, auth_headers_sarah, auth_headers_marcus):
    # Find Sarah's Japan trip
    trips = client.get("/api/trips", headers=auth_headers_sarah).json()
    japan_trips = [t for t in trips if "Grand Japan Discovery" in t["name"]]
    assert len(japan_trips) > 0
    sarah_trip_id = japan_trips[0]["id"]
    
    # Sarah can view her trip detail
    detail = client.get(f"/api/trips/{sarah_trip_id}", headers=auth_headers_sarah)
    assert detail.status_code == 200
    assert detail.json()["id"] == sarah_trip_id
    
    # Marcus cannot view Sarah's private trip by URL tampering
    # First ensure it's private
    client.patch(f"/api/trips/{sarah_trip_id}", json={"visibility": "private"}, headers=auth_headers_sarah)
    client.delete(f"/api/trips/{sarah_trip_id}/share", headers=auth_headers_sarah)
    
    forbidden = client.get(f"/api/trips/{sarah_trip_id}", headers=auth_headers_marcus)
    assert forbidden.status_code in (403, 404)
