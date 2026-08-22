import pytest

def test_indian_destinations_and_search(client, auth_headers_priya):
    # 1. Search by Destination Name
    resp = client.get("/api/cities?q=Munnar")
    assert resp.status_code == 200
    munnar_list = resp.json()
    assert len(munnar_list) >= 1
    munnar = munnar_list[0]
    assert munnar["name"] == "Munnar"
    assert munnar["state"] == "Kerala"
    assert munnar["country"] == "India"
    assert munnar["rating"] >= 4.5
    assert "static/images/destinations/munnar.svg" in munnar["image_url"]

    # 2. Search by State Name
    kerala_resp = client.get("/api/cities?q=Kerala")
    assert kerala_resp.status_code == 200
    kerala_cities = [c["name"] for c in kerala_resp.json()]
    assert "Munnar" in kerala_cities
    assert "Alleppey" in kerala_cities
    assert "Kochi" in kerala_cities or "Varkala" in kerala_cities

    # 3. Search by Activity Keyword (e.g. Tea Plantation, Desert Safari, Fort)
    tea_search = client.get("/api/cities?q=Tea")
    assert tea_search.status_code == 200
    tea_city_names = [c["name"] for c in tea_search.json()]
    assert "Munnar" in tea_city_names or "Darjeeling" in tea_city_names

    desert_search = client.get("/api/cities?q=Desert")
    assert desert_search.status_code == 200
    desert_city_names = [c["name"] for c in desert_search.json()]
    assert "Jaisalmer" in desert_city_names

    # 4. Filter by State
    rajasthan_filter = client.get("/api/cities?state=Rajasthan")
    assert rajasthan_filter.status_code == 200
    raj_cities = [c["name"] for c in rajasthan_filter.json()]
    assert "Jaipur" in raj_cities
    assert "Udaipur" in raj_cities
    assert "Jodhpur" in raj_cities
    assert "Jaisalmer" in raj_cities

    # 5. Filter by Region
    south_resp = client.get("/api/cities?region=South India")
    assert south_resp.status_code == 200
    assert len(south_resp.json()) >= 4

    # 6. Filter by Rating & Sort by Rating Desc
    rating_resp = client.get("/api/cities?min_rating=4.7&sort_by=rating_desc")
    assert rating_resp.status_code == 200
    rated_cities = rating_resp.json()
    assert all(c["rating"] >= 4.7 for c in rated_cities)
    for i in range(len(rated_cities) - 1):
        assert rated_cities[i]["rating"] >= rated_cities[i+1]["rating"]

def test_add_destination_and_activity_to_trip(client, auth_headers_priya):
    # 1. Create a trip for Priya
    trip_resp = client.post("/api/trips", json={
        "name": "Kerala Winter Escape",
        "description": "Tea hills and backwaters in Kerala",
        "start_date": "2026-12-01",
        "end_date": "2026-12-10",
        "currency": "INR",
        "budget_threshold": 30000.0,
        "cover_photo_url": "/static/images/banners/kerala.svg"
    }, headers=auth_headers_priya)
    assert trip_resp.status_code == 201
    trip_id = trip_resp.json()["id"]

    # 2. Get Munnar city ID
    cities = client.get("/api/cities?q=Munnar").json()
    munnar_id = cities[0]["id"]

    # 3. Add Munnar as stop
    stop_resp = client.post(f"/api/trips/{trip_id}/stops", json={
        "city_id": munnar_id,
        "start_date": "2026-12-01",
        "end_date": "2026-12-04",
        "notes": "Scenic tea plantation resort"
    }, headers=auth_headers_priya)
    assert stop_resp.status_code == 201
    stop_id = stop_resp.json()["id"]

    # 4. Search and Add Tea Plantation Activity
    act_search = client.get("/api/activities?q=Tea&cityId=" + munnar_id).json()
    assert len(act_search) >= 1
    tea_act = [a for a in act_search if "Tea Plantation Walk" in a["name"]][0]

    add_act_resp = client.post(f"/api/stops/{stop_id}/activities", json={
        "title": tea_act["name"],
        "description": tea_act["description"],
        "category": tea_act["category"],
        "date": "2026-12-02",
        "start_time": "09:00",
        "end_time": "12:00",
        "estimated_cost": tea_act["estimated_cost"],
        "currency": "INR",
        "activity_id": tea_act["id"]
    }, headers=auth_headers_priya)
    assert add_act_resp.status_code == 201

    # 5. Verify Trip Detail & Budget
    trip_detail = client.get(f"/api/trips/{trip_id}", headers=auth_headers_priya).json()
    assert len(trip_detail["stops"]) == 1
    assert trip_detail["stops"][0]["city"]["name"] == "Munnar"
    assert len(trip_detail["stops"][0]["activities"]) == 1
    assert "Tea" in trip_detail["stops"][0]["activities"][0]["title"]
