def test_add_stop_and_date_validation(client, auth_headers_sarah):
    # Create test trip
    trip_resp = client.post("/api/trips", json={
        "name": "Iberian Explorer",
        "start_date": "2026-05-01",
        "end_date": "2026-05-10",
        "currency": "EUR"
    }, headers=auth_headers_sarah)
    trip_id = trip_resp.json()["id"]
    
    # Get city id for Barcelona
    cities = client.get("/api/cities?q=Barcelona").json()
    bcn_id = cities[0]["id"]
    
    # Valid stop
    stop_resp = client.post(f"/api/trips/{trip_id}/stops", json={
        "city_id": bcn_id,
        "start_date": "2026-05-01",
        "end_date": "2026-05-05",
        "notes": "Eixample district"
    }, headers=auth_headers_sarah)
    assert stop_resp.status_code == 201
    stop_id = stop_resp.json()["id"]
    
    # Invalid stop dates outside trip bounds
    invalid_stop = client.post(f"/api/trips/{trip_id}/stops", json={
        "city_id": bcn_id,
        "start_date": "2026-05-11",
        "end_date": "2026-05-15"
    }, headers=auth_headers_sarah)
    assert invalid_stop.status_code == 400
    
    # Add activity to stop
    act_resp = client.post(f"/api/stops/{stop_id}/activities", json={
        "title": "Sagrada Familia Architecture Tour",
        "category": "Sightseeing",
        "date": "2026-05-02",
        "start_time": "10:00",
        "end_time": "12:30",
        "estimated_cost": 42.0
    }, headers=auth_headers_sarah)
    assert act_resp.status_code == 201
    act_id = act_resp.json()["id"]
    
    # Activity date outside stop bounds
    invalid_act = client.post(f"/api/stops/{stop_id}/activities", json={
        "title": "Out of bounds activity",
        "date": "2026-05-08"
    }, headers=auth_headers_sarah)
    assert invalid_act.status_code == 400

def test_reorder_stops(client, auth_headers_sarah):
    trip_resp = client.post("/api/trips", json={
        "name": "Multi-Stop Roadtrip",
        "start_date": "2026-06-01",
        "end_date": "2026-06-15"
    }, headers=auth_headers_sarah)
    trip_id = trip_resp.json()["id"]
    
    cities = client.get("/api/cities").json()
    c1, c2 = cities[0]["id"], cities[1]["id"]
    
    s1 = client.post(f"/api/trips/{trip_id}/stops", json={"city_id": c1, "start_date": "2026-06-01", "end_date": "2026-06-05"}, headers=auth_headers_sarah).json()
    s2 = client.post(f"/api/trips/{trip_id}/stops", json={"city_id": c2, "start_date": "2026-06-05", "end_date": "2026-06-10"}, headers=auth_headers_sarah).json()
    
    reorder_resp = client.post(f"/api/trips/{trip_id}/stops/reorder", json={"stop_ids": [s2["id"], s1["id"]]}, headers=auth_headers_sarah)
    assert reorder_resp.status_code == 200
    updated = reorder_resp.json()
    assert updated[0]["id"] == s2["id"]
    assert updated[1]["id"] == s1["id"]
