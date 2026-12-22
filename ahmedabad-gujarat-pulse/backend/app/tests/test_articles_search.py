def test_multilingual_articles_editorial_workflow_and_search(
    client, journalist_headers, editor_headers, admin_headers
):
    cats = client.get("/api/v1/categories").json()
    locs = client.get("/api/v1/locations/cities").json()
    tech_cat = next(c for c in cats if c["slug"] == "technology")
    ahm_loc = next(l for l in locs if l["city_name"] == "Ahmedabad")

    # Journalist creates article (auto-clamped to Draft/Pending Review)
    created = client.post(
        "/api/v1/articles",
        headers=journalist_headers,
        json={
            "title": "Ahmedabad Smart Grid Sensor Rollout",
            "short_description": "Automated outage detection across west Ahmedabad.",
            "content": "First paragraph.\n\nSecond paragraph.",
            "category_id": tech_cat["id"],
            "location_id": ahm_loc["id"],
            "language": "en",
            "status": "Published",
            "tags": ["SmartGrid", "AMC"],
            "translations": {
                "gu": {
                    "title": "અમદાવાદ સ્માર્ટ ગ્રીડ સેન્સર રોલઆઉટ",
                    "short_description": "પશ્ચિમ અમદાવાદમાં ઓટોમેટેડ સિસ્ટમ.",
                    "content_paragraphs": ["ગુજરાતી ફકરો."],
                }
            },
        },
    )
    assert created.status_code == 201
    art = created.json()
    assert art["status"] == "Pending Review"

    # Editor approves & publishes
    pub = client.post(
        f"/api/v1/admin/articles/{art['id']}/approve",
        headers=editor_headers,
        json={"note": "Verified with AMC desk"},
    )
    assert pub.status_code == 200
    assert pub.json()["status"] == "Published"

    # Full-text search + Gujarati lang response
    search = client.get(
        "/api/v1/articles/search",
        params={"q": "Smart Grid", "city": "Ahmedabad", "lang": "gu"},
    )
    assert search.status_code == 200
    assert search.json()["total"] >= 1
    assert search.json()["items"][0]["localizedHeadline"] == "અમદાવાદ સ્માર્ટ ગ્રીડ સેન્સર રોલઆઉટ"

    # Admin deletes test article
    deleted = client.delete(f"/api/v1/articles/{art['id']}", headers=admin_headers)
    assert deleted.status_code == 200
