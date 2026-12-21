import hashlib
import hmac


def test_order_lifecycle_inventory_deduction_and_razorpay_verification(
    client, customer_auth, admin_headers
):
    headers = customer_auth["headers"]

    # Check initial stock of TDV-AMR-002 (1 per variant)
    prod_before = client.get("/api/v1/products/TDV-AMR-002").json()
    variant = prod_before["variants"][0]
    initial_stock = variant["stockQuantity"]
    assert initial_stock >= 1

    # Add to cart
    add = client.post(
        "/api/v1/cart/items",
        headers=headers,
        json={
            "product_id": "TDV-AMR-002",
            "variant_id": variant["id"],
            "quantity": 1,
        },
    )
    assert add.status_code == 201

    # Create order -> reserves stock and creates Pending order
    order_resp = client.post(
        "/api/v1/orders",
        headers=headers,
        json={
            "paymentMethod": "Razorpay",
            "shippingAddress": {
                "fullName": "Test Shopper",
                "email": "shopper@thedripvault.test",
                "phone": "+1-212-555-0111",
                "line1": "420 Mercer Street",
                "city": "New York",
                "state": "NY",
                "postalCode": "10013",
                "country": "United States",
            },
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    assert order["status"] == "Pending"

    # Initialize payment order
    pay_init = client.post(
        "/api/v1/payments/create-order",
        headers=headers,
        json={"order_id": order["id"], "provider": "Razorpay"},
    )
    assert pay_init.status_code == 201
    rzp_order_id = pay_init.json()["providerOrderId"]

    # Tampered signature rejected
    bad_verify = client.post(
        "/api/v1/payments/verify",
        headers=headers,
        json={
            "order_id": order["id"],
            "razorpay_order_id": rzp_order_id,
            "razorpay_payment_id": "pay_test_999",
            "razorpay_signature": "invalid_signature",
        },
    )
    assert bad_verify.status_code == 400

    # Compute valid HMAC-SHA256 signature using test secret
    from app.core.config import get_settings

    secret = get_settings().RAZORPAY_KEY_SECRET or "rzp_test_secret_placeholder"
    payment_id = "pay_test_valid_001"
    sig = hmac.new(
        secret.encode("utf-8"),
        f"{rzp_order_id}|{payment_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    verify_ok = client.post(
        "/api/v1/payments/verify",
        headers=headers,
        json={
            "order_id": order["id"],
            "razorpay_order_id": rzp_order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": sig,
        },
    )
    assert verify_ok.status_code == 200
    assert verify_ok.json()["status"] == "Confirmed"
    assert verify_ok.json()["paymentStatus"] == "Paid"

    # Stock deducted permanently
    prod_after = client.get("/api/v1/products/TDV-AMR-002").json()
    variant_after = next(v for v in prod_after["variants"] if v["id"] == variant["id"])
    assert variant_after["stockQuantity"] == initial_stock - 1

    # Cancel order -> restores inventory
    cancel_resp = client.post(
        f"/api/v1/orders/{order['id']}/cancel",
        headers=headers,
        json={"reason": "Changed size"},
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "Cancelled"

    prod_restored = client.get("/api/v1/products/TDV-AMR-002").json()
    variant_restored = next(
        v for v in prod_restored["variants"] if v["id"] == variant["id"]
    )
    assert variant_restored["stockQuantity"] == initial_stock

    # Admin can inspect orders list
    admin_orders = client.get("/api/v1/admin/orders", headers=admin_headers)
    assert admin_orders.status_code == 200
    assert any(o["id"] == order["id"] for o in admin_orders.json())
