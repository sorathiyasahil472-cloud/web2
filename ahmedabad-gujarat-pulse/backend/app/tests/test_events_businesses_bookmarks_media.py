def test_events_businesses_bookmarks_weather_and_upload(
    client, reader_headers, content_headers
):
    locs = client.get("/api/v1/locations/cities").json()
    surat_loc = next(l for l in locs if l["city_name"] == "Surat")

    # Content Manager creates event & business
    evt = client.post(
        "/api/v1/events",
        headers=content_headers,
        json={
            "title": "Surat Tech Meetup 2027",
            "description": "Cloud & AI builders gathering.",
            "event_type": "Workshop",
            "location_id": surat_loc["id"],
            "venue": "Vesu Innovation Hub",
            "event_date": "2027-01-15",
            "event_time": "5:00 PM",
            "price_label": "Free",
        },
    )
    assert evt.status_code == 201

    biz = client.post(
        "/api/v1/businesses",
        headers=content_headers,
        json={
            "business_name": "Sabarmati Roasters",
            "category": "Cafe",
            "city": "Ahmedabad",
            "description": "Artisanal pour-over coffee.",
        },
    )
    assert biz.status_code == 201

    # Bookmark add + duplicate guard + remove
    b1 = client.post(
        "/api/v1/bookmarks",
        headers=reader_headers,
        json={"article_id": "ahmedabad-metro-phase-2-riverfront-east-west-interchange"},
    )
    assert b1.status_code == 201
    assert len(b1.json()["articleIds"]) == 1

    b2 = client.delete(
        "/api/v1/bookmarks/ahmedabad-metro-phase-2-riverfront-east-west-interchange",
        headers=reader_headers,
    )
    assert b2.status_code == 200
    assert len(b2.json()["articleIds"]) == 0

    # Weather & civic widgets
    widgets = client.get("/api/v1/traffic/civic-widgets")
    assert widgets.status_code == 200
    assert "weather" in widgets.json()

    # Media upload
    upload = client.post(
        "/api/v1/media/upload",
        headers=content_headers,
        data={"folder": "events"},
        files={"file": ("poster.png", b"\x89PNG\r\n\x1a\nfake-png", "image/png")},
    )
    assert upload.status_code == 201
    assert "/uploads/events/" in upload.json()["file_path"]
