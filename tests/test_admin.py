def test_admin_authorization_guard(client, auth_headers_sarah, auth_headers_admin):
    # Regular user is forbidden from admin analytics
    forbidden_resp = client.get("/api/admin/analytics/overview", headers=auth_headers_sarah)
    assert forbidden_resp.status_code == 403
    
    # Admin is authorized
    admin_resp = client.get("/api/admin/analytics/overview", headers=auth_headers_admin)
    assert admin_resp.status_code == 200
    data = admin_resp.json()
    assert "kpis" in data
    assert data["kpis"]["total_users"] >= 2
    assert len(data["top_cities"]) >= 1

def test_admin_user_management(client, auth_headers_admin):
    users_resp = client.get("/api/admin/users", headers=auth_headers_admin)
    assert users_resp.status_code == 200
    users = users_resp.json()
    assert len(users) >= 2
