def test_brands_categories_and_product_search_filters(client):
    brands = client.get("/api/v1/brands")
    assert brands.status_code == 200
    brand_slugs = {b["slug"] for b in brands.json()}
    assert {
        "amiri",
        "chrome-hearts",
        "rolex",
        "nike",
        "puma",
        "us-polo-assn",
        "woodland",
        "shoppers-stop",
    }.issubset(brand_slugs)

    # Filter products by brand + price + sort
    resp = client.get(
        "/api/v1/products",
        params={"brand": "amiri", "sort": "price-asc", "page": 1, "page_size": 10},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 2
    assert all(item["brandSlug"] == "amiri" for item in data["items"])

    # Search by query
    search_resp = client.get("/api/v1/products", params={"q": "Submariner"})
    assert search_resp.status_code == 200
    assert any("Submariner" in p["name"] for p in search_resp.json()["items"])

    # Single product lookup by code + related
    pdp = client.get("/api/v1/products/TDV-AMR-001")
    assert pdp.status_code == 200
    assert len(pdp.json()["variants"]) > 0

    rel = client.get("/api/v1/products/TDV-AMR-001/related")
    assert rel.status_code == 200
    assert isinstance(rel.json(), list)


def test_admin_can_create_brand_and_product(client, admin_headers):
    brand_resp = client.post(
        "/api/v1/admin/brands",
        headers=admin_headers,
        json={
            "name": "Rick Owens",
            "origin": "Paris, France",
            "founded": "1994",
            "tagline": "Architectural brutalist luxury.",
        },
    )
    assert brand_resp.status_code == 201
    brand = brand_resp.json()

    cats = client.get("/api/v1/categories").json()
    outerwear = next(c for c in cats if c["slug"] == "outerwear")

    prod_resp = client.post(
        "/api/v1/admin/products",
        headers=admin_headers,
        json={
            "sku": "TDV-RO-101",
            "name": "Rick Owens Bauhaus Leather Flight Jacket",
            "brand_id": brand["id"],
            "category_id": outerwear["id"],
            "description": "Heavy calfskin flight silhouette.",
            "regular_price": "2200.00",
            "discount_percent": 0,
            "is_new_arrival": True,
            "variants": [
                {
                    "sku": "TDV-RO-101-M-BLK",
                    "size": "M",
                    "color_name": "Black",
                    "color_hex": "#111111",
                    "stock_quantity": 4,
                }
            ],
        },
    )
    assert prod_resp.status_code == 201
    created_prod = prod_resp.json()
    assert created_prod["brand"] == "Rick Owens"
    assert created_prod["stockQuantity"] == 4
