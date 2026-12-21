from decimal import Decimal
from typing import Any, Dict, List

from app.models.brand import Brand
from app.models.order import Order
from app.models.product import Category, Product
from app.models.shopping import Cart, Wishlist
from app.models.user import User, UserAddress


def serialize_user(user: User) -> Dict[str, Any]:
    """Serialize a User ORM instance for auth and profile endpoints."""
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "phone": user.phone or "",
        "tier": user.tier,
        "role": user.role.name if user.role else "Customer",
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def serialize_address(addr: UserAddress) -> Dict[str, Any]:
    """Serialize UserAddress matching frontend camelCase expectations."""
    return {
        "id": str(addr.id),
        "label": addr.label,
        "fullName": addr.full_name,
        "phone": addr.phone,
        "line1": addr.line1,
        "line2": addr.line2 or "",
        "city": addr.city,
        "state": addr.state or "",
        "postalCode": addr.postal_code,
        "country": addr.country,
        "isDefault": addr.is_default,
    }


def serialize_brand(brand: Brand) -> Dict[str, Any]:
    """Serialize Brand matching frontend brand card/banner structure."""
    return {
        "id": str(brand.id),
        "slug": brand.slug,
        "name": brand.name,
        "monogram": brand.monogram or brand.name[:3].upper(),
        "origin": brand.origin or "",
        "founded": brand.founded or "",
        "tagline": brand.tagline or "",
        "description": brand.description or "",
        "logoUrl": brand.logo_url or "",
        "cardImage": brand.card_image_url or "",
        "bannerImage": brand.banner_image_url or "",
        "collections": brand.collections or [],
        "featured": brand.featured,
        "isActive": brand.is_active,
    }


def serialize_category(category: Category) -> Dict[str, Any]:
    """Serialize Category matching frontend category structure."""
    return {
        "id": str(category.id),
        "slug": category.slug,
        "name": category.name,
        "subtitle": category.subtitle or "",
        "image": category.image_url or "",
        "isActive": category.is_active,
    }


def serialize_product(product: Product) -> Dict[str, Any]:
    """Serialize Product with variants, images, sizes, colors, and stock status."""
    active_variants = [v for v in product.variants if v.is_active]

    sizes: List[str] = []
    seen_sizes = set()
    colors: List[Dict[str, str]] = []
    seen_colors = set()
    total_stock = 0

    serialized_variants = []
    for variant in active_variants:
        if variant.size not in seen_sizes:
            seen_sizes.add(variant.size)
            sizes.append(variant.size)
        if variant.color_name not in seen_colors:
            seen_colors.add(variant.color_name)
            colors.append({"name": variant.color_name, "hex": variant.color_hex})

        qty = variant.inventory.quantity if variant.inventory else 0
        reserved = variant.inventory.reserved_quantity if variant.inventory else 0
        available = max(0, qty - reserved)
        total_stock += available

        serialized_variants.append(
            {
                "id": str(variant.id),
                "sku": variant.sku,
                "size": variant.size,
                "colorName": variant.color_name,
                "colorHex": variant.color_hex,
                "priceOverride": float(variant.price_override)
                if variant.price_override is not None
                else None,
                "stockQuantity": available,
            }
        )

    if total_stock <= 0:
        stock_status = "Out of Stock"
    elif total_stock <= 5:
        stock_status = "Low Stock"
    else:
        stock_status = "In Stock"

    images = [img.image_url for img in sorted(product.images, key=lambda i: i.sort_order)]
    regular_price = float(product.regular_price)
    discount_price = (
        float(product.discount_price)
        if product.discount_price is not None
        else round(regular_price * (1 - (product.discount_percent or 0) / 100), 2)
    )

    return {
        "id": product.code,
        "uuid": str(product.id),
        "code": product.code,
        "slug": product.slug,
        "sku": product.sku,
        "name": product.name,
        "brand": product.brand.name if product.brand else "",
        "brandSlug": product.brand.slug if product.brand else "",
        "brandId": str(product.brand_id),
        "category": product.category.name if product.category else "",
        "categorySlug": product.category.slug if product.category else "",
        "categoryId": str(product.category_id),
        "description": product.description,
        "price": regular_price,
        "regularPrice": regular_price,
        "discountPrice": discount_price,
        "discount": product.discount_percent,
        "images": images,
        "sizes": sizes,
        "colors": colors,
        "variants": serialized_variants,
        "stockQuantity": total_stock,
        "stockStatus": stock_status,
        "status": product.status,
        "rating": float(product.rating),
        "reviewCount": product.review_count,
        "isFeatured": product.is_featured,
        "isTrending": product.is_trending,
        "isNewArrival": product.is_new_arrival,
        "isBestSeller": product.is_best_seller,
        "popularity": product.popularity,
        "collection": product.collection_name or "",
        "specifications": product.specifications or [],
        "createdAt": product.created_at.isoformat() if product.created_at else None,
        "updatedAt": product.updated_at.isoformat() if product.updated_at else None,
    }


def compute_effective_unit_price(regular_price: Decimal, discount_percent: int, price_override: Decimal | None) -> Decimal:
    """Compute effective discounted unit price on the server."""
    base = price_override if price_override is not None else regular_price
    if discount_percent and discount_percent > 0:
        return (base * (Decimal("100") - Decimal(discount_percent)) / Decimal("100")).quantize(Decimal("0.01"))
    return base.quantize(Decimal("0.01"))


def serialize_cart(cart: Cart) -> Dict[str, Any]:
    """Serialize persistent cart with server-calculated totals."""
    serialized_items = []
    subtotal = Decimal("0.00")
    discounted_subtotal = Decimal("0.00")
    total_count = 0

    for item in cart.items:
        product = item.product
        variant = item.variant
        base_price = (
            variant.price_override
            if variant and variant.price_override is not None
            else product.regular_price
        )
        effective_unit = compute_effective_unit_price(
            product.regular_price,
            product.discount_percent,
            variant.price_override if variant else None,
        )
        line_regular = base_price * item.quantity
        line_discounted = effective_unit * item.quantity
        subtotal += line_regular
        discounted_subtotal += line_discounted
        total_count += item.quantity

        images = sorted(product.images, key=lambda img: img.sort_order)
        primary_image = images[0].image_url if images else ""
        available_stock = (
            max(0, variant.inventory.quantity - variant.inventory.reserved_quantity)
            if variant and variant.inventory
            else 0
        )

        serialized_items.append(
            {
                "id": str(item.id),
                "lineKey": f"{product.code}__{variant.size}__{variant.color_name}",
                "productId": product.code,
                "productUuid": str(product.id),
                "variantId": str(variant.id),
                "name": product.name,
                "brand": product.brand.name if product.brand else "",
                "brandSlug": product.brand.slug if product.brand else "",
                "image": primary_image,
                "price": float(base_price),
                "unitPrice": float(effective_unit),
                "discount": product.discount_percent,
                "size": variant.size,
                "color": variant.color_name,
                "quantity": item.quantity,
                "availableStock": available_stock,
            }
        )

    discount_savings = max(Decimal("0.00"), subtotal - discounted_subtotal)
    shipping = (
        Decimal("0.00")
        if discounted_subtotal == Decimal("0.00") or discounted_subtotal >= Decimal("300.00")
        else Decimal("25.00")
    )
    estimated_total = discounted_subtotal + shipping

    return {
        "id": str(cart.id),
        "items": serialized_items,
        "subtotal": float(subtotal),
        "discountedSubtotal": float(discounted_subtotal),
        "discountSavings": float(discount_savings),
        "shipping": float(shipping),
        "estimatedTotal": float(estimated_total),
        "totalCount": total_count,
    }


def serialize_wishlist(wishlist: Wishlist) -> Dict[str, Any]:
    """Serialize wishlist containing full product cards and IDs."""
    items = []
    product_ids = []
    for wi in wishlist.items:
        if wi.product:
            product_ids.append(wi.product.code)
            items.append(
                {
                    "id": str(wi.id),
                    "productId": wi.product.code,
                    "product": serialize_product(wi.product),
                    "addedAt": wi.created_at.isoformat() if wi.created_at else None,
                }
            )
    return {
        "id": str(wishlist.id),
        "productIds": product_ids,
        "items": items,
        "count": len(items),
    }


def serialize_order(order: Order) -> Dict[str, Any]:
    """Serialize Order matching frontend AccountOrdersPage / OrderDetailsPage."""
    return {
        "id": order.order_number,
        "uuid": str(order.id),
        "orderNumber": order.order_number,
        "createdAt": order.created_at.isoformat() if order.created_at else None,
        "status": order.status,
        "paymentMethod": order.payment_method,
        "paymentStatus": order.payment_status,
        "subtotal": float(order.subtotal),
        "discountSavings": float(order.discount_savings),
        "couponDiscount": float(order.coupon_discount),
        "shipping": float(order.shipping_cost),
        "total": float(order.total),
        "shippingAddress": order.shipping_address_snapshot,
        "billingAddress": order.billing_address_snapshot,
        "items": [
            {
                "id": str(item.id),
                "productId": item.product_code,
                "name": item.product_name,
                "brand": item.brand_name,
                "size": item.size,
                "color": item.color,
                "quantity": item.quantity,
                "unitPrice": float(item.unit_price),
                "lineTotal": float(item.line_total),
                "image": item.image_url or "",
            }
            for item in order.items
        ],
        "statusHistory": [
            {
                "status": entry.status,
                "note": entry.note or "",
                "createdAt": entry.created_at.isoformat() if entry.created_at else None,
            }
            for entry in order.status_history
        ],
    }
