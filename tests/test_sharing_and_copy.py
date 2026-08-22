def test_public_sharing_and_copying(client, auth_headers_sarah, auth_headers_marcus):
    # Find Sarah's Japan trip
    trips = client.get("/api/trips", headers=auth_headers_sarah).json()
    japan_trips = [t for t in trips if "Grand Japan Discovery" in t["name"]]
    assert len(japan_trips) > 0
    trip_id = japan_trips[0]["id"]
    
    # Share trip
    share_resp = client.post(f"/api/trips/{trip_id}/share", headers=auth_headers_sarah)
    assert share_resp.status_code == 200
    token = share_resp.json()["share_token"]
    
    # Unauthenticated visitor can view read-only itinerary
    public_resp = client.get(f"/api/public/itineraries/{token}")
    assert public_resp.status_code == 200
    pub_data = public_resp.json()
    assert "Grand Japan Discovery" in pub_data["name"]
    assert len(pub_data["stops"]) >= 1
    assert "budget_summary" in pub_data
    
    # Marcus copies the trip into his account
    copy_resp = client.post(f"/api/public/itineraries/{token}/copy", headers=auth_headers_marcus)
    assert copy_resp.status_code == 201
    new_trip_id = copy_resp.json()["new_trip_id"]
    
    # Marcus now owns this new trip independently
    marcus_trip = client.get(f"/api/trips/{new_trip_id}", headers=auth_headers_marcus)
    assert marcus_trip.status_code == 200
    assert "Copy of" in marcus_trip.json()["name"]
    assert len(marcus_trip.json()["stops"]) == len(pub_data["stops"])

def test_revoke_share(client, auth_headers_sarah):
    trips = client.get("/api/trips", headers=auth_headers_sarah).json()
    trip_id = trips[0]["id"]
    
    share_resp = client.post(f"/api/trips/{trip_id}/share", headers=auth_headers_sarah)
    token = share_resp.json()["share_token"]
    
    # Revoke share
    unshare = client.delete(f"/api/trips/{trip_id}/share", headers=auth_headers_sarah)
    assert unshare.status_code == 200
    
    # Public access is now revoked (404)
    public_resp = client.get(f"/api/public/itineraries/{token}")
    assert public_resp.status_code == 404
