def test_persistent_cart_and_wishlist_flow(client, customer_auth):
    headers = customer_auth["headers"]

    # Add to wishlist twice -> duplicate prevented
    w1 = client.post(
        "/api/v1/wishlist/items",
        headers=headers,
        json={"product_id": "TDV-CH-003"},
    )
    assert w1.status_code == 201
    w2 = client.post(
        "/api/v1/wishlist/items",
        headers=headers,
        json={"product_id": "TDV-CH-003"},
    )
    assert w2.status_code == 201
    assert w2.json()["count"] == 1

    # Move wishlist item to cart
    moved = client.post(
        "/api/v1/wishlist/items/TDV-CH-003/move-to-cart",
        headers=headers,
        json={"size": "L", "color": "Pitch Black", "quantity": 1},
    )
    assert moved.status_code == 200
    assert moved.json()["wishlist"]["count"] == 0
    assert moved.json()["cart"]["totalCount"] == 1

    cart_item_id = moved.json()["cart"]["items"][0]["id"]

    # Update quantity
    upd = client.patch(
        f"/api/v1/cart/items/{cart_item_id}",
        headers=headers,
        json={"quantity": 2},
    )
    assert upd.status_code == 200
    assert upd.json()["totalCount"] == 2
    assert upd.json()["subtotal"] == 2760.0

    # Clear cart
    cleared = client.delete("/api/v1/cart", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["totalCount"] == 0
