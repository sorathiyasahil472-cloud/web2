def test_register_login_refresh_and_profile(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aria Vance",
            "email": "aria.vance@thedripvault.test",
            "phone": "+1-212-555-0144",
            "password": "SecretPassword1!",
        },
    )
    assert reg.status_code == 201
    reg_data = reg.json()
    assert reg_data["user"]["role"] == "Customer"
    assert "access_token" in reg_data
    assert "refresh_token" in reg_data

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Aria Duplicate",
            "email": "aria.vance@thedripvault.test",
            "password": "SecretPassword1!",
        },
    )
    assert dup.status_code == 409

    # Login succeeds
    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "aria.vance@thedripvault.test",
            "password": "SecretPassword1!",
        },
    )
    assert login.status_code == 200
    tokens = login.json()

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "aria.vance@thedripvault.test",
            "password": "WrongPassword!",
        },
    )
    assert bad_login.status_code == 401

    # Get & update current profile
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "aria.vance@thedripvault.test"

    updated = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={"name": "Aria Vance-Sterling"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Aria Vance-Sterling"

    # Refresh token flow
    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    assert "access_token" in refreshed.json()


def test_admin_routes_protected_from_customers(client, customer_auth, admin_headers):
    # Unauthenticated blocked
    unauth = client.get("/api/v1/admin/stats")
    assert unauth.status_code == 401

    # Customer forbidden
    cust_resp = client.get("/api/v1/admin/stats", headers=customer_auth["headers"])
    assert cust_resp.status_code == 403

    # Admin allowed
    admin_resp = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert admin_resp.status_code == 200
    stats = admin_resp.json()
    assert stats["totalBrands"] >= 8
    assert stats["totalProducts"] >= 16
