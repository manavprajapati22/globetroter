def test_budget_aggregation_and_alerts(client, auth_headers_sarah):
    trip_resp = client.post("/api/trips", json={
        "name": "Budget Vacation",
        "start_date": "2026-07-01",
        "end_date": "2026-07-03",
        "currency": "USD",
        "budget_threshold": 300.0,
        "daily_budget_limit": 150.0
    }, headers=auth_headers_sarah)
    trip_id = trip_resp.json()["id"]
    
    # Add costs
    client.post(f"/api/trips/{trip_id}/costs", json={
        "category": "transport",
        "amount": 120.0,
        "date": "2026-07-01",
        "description": "Express Train"
    }, headers=auth_headers_sarah)
    
    client.post(f"/api/trips/{trip_id}/costs", json={
        "category": "stay",
        "amount": 100.0,
        "date": "2026-07-01",
        "description": "Hotel Night 1"
    }, headers=auth_headers_sarah)
    
    # Check budget
    budget_resp = client.get(f"/api/trips/{trip_id}/budget", headers=auth_headers_sarah)
    assert budget_resp.status_code == 200
    b = budget_resp.json()
    assert b["total_cost"] == 220.0
    assert b["category_totals"]["transport"] == 120.0
    assert b["category_totals"]["stay"] == 100.0
    # Day 2026-07-01 is 220.0 which exceeds daily_budget_limit of 150.0
    assert "2026-07-01" in b["over_budget_days"]
    assert b["is_over_budget"] is True
