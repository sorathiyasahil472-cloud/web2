def test_registration_login_profile_and_rbac(client, reader_headers, admin_headers):
    me = client.get("/api/v1/users/me", headers=reader_headers)
    assert me.status_code == 200
    assert me.json()["role"] == "Reader"

    upd = client.patch(
        "/api/v1/users/me",
        headers=reader_headers,
        json={"city": "Gandhinagar", "preferred_language": "gu"},
    )
    assert upd.status_code == 200
    assert upd.json()["city"] == "Gandhinagar"

    # Reader blocked from admin stats
    forbidden = client.get("/api/v1/admin/stats", headers=reader_headers)
    assert forbidden.status_code == 403

    # Admin allowed
    allowed = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert allowed.status_code == 200
    assert allowed.json()["totalArticles"] >= 10
