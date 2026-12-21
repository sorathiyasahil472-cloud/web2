# THE DRIP VAULT — Frontend-to-Backend Integration Plan

## 1. Existing React Frontend Audit

### Pages & Routes (`src/routes/AppRoutes.jsx`)
| Route | Component | Data & Actions Required |
|---|---|---|
| `/` | `HomePage` | Featured brands, trending/new/best-seller products, category counts, newsletter subscription |
| `/brands` | `BrandsPage` | All active brands with product counts |
| `/brands/:slug` | `BrandDetailsPage` | Brand details, banner, collections filter, filtered & sorted brand products |
| `/shop` | `ShopPage` | Multi-filter catalog (`category`, `brand`, `minPrice`, `maxPrice`, `size`, `color`), sort, pagination |
| `/product/:id` | `ProductDetailsPage` | Single product by ID/code/slug, variants (size/color), specs, reviews, related products, add to cart/wishlist |
| `/cart` | `CartPage` | Persistent cart items, quantity update, remove item, server-calculated subtotal, discount savings, shipping, total |
| `/checkout` | `CheckoutPage` | Shipping/billing addresses, coupon code, shipping method, payment method (Razorpay / COD / Card / Wire), order creation & payment verification |
| `/search` | `SearchPage` | Search across brands and products (`?q=...`) |
| `/wishlist` | `WishlistPage` | User wishlist items, remove, move to cart |
| `/login` | `LoginPage` | Email/password login -> JWT access + refresh tokens + user profile |
| `/register` | `RegisterPage` | User registration -> Customer role assignment + JWT session |
| `/forgot-password` | `ForgotPasswordPage` | Request password reset token + reset password endpoint |
| `/account` | `AccountLayout` + `AccountProfilePage` | Protected current user profile read & update (`name`, `phone`, `email`) |
| `/account/orders` | `AccountOrdersPage` | Authenticated user's order history |
| `/account/orders/:orderId` | `AccountOrderDetailsPage` | Order details, items, shipping address, status history, cancellation, return request |
| `/account/addresses` | `AccountAddressesPage` | CRUD for `user_addresses` + set default address |

### Frontend Contexts & Services Mapped to `/api/v1`
- `apiClient.js`: Base URL `VITE_API_BASE_URL` (`http://localhost:8000/api/v1`), attaches `Authorization: Bearer <access_token>`, transparently refreshes expired access tokens via `POST /api/v1/auth/refresh`.
- `AuthContext.jsx` & `authService.js`:
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/refresh`
  - `POST /api/v1/auth/logout`
  - `POST /api/v1/auth/forgot-password`
  - `POST /api/v1/auth/reset-password`
  - `GET /api/v1/users/me`
  - `PATCH /api/v1/users/me`
  - `GET/POST/PATCH/DELETE /api/v1/addresses`
- `CatalogContext.jsx`, `brandService.js`, `productService.js`:
  - `GET /api/v1/brands`, `GET /api/v1/brands/{slug}`, `GET /api/v1/brands/{slug}/products`
  - `GET /api/v1/categories`
  - `GET /api/v1/products` (pagination, search `q`, `brand`, `category`, `min_price`, `max_price`, `size`, `color`, `in_stock`, `featured`, `new_arrival`, `best_seller`, `sort`)
  - `GET /api/v1/products/{id_or_code}` & `GET /api/v1/products/{id_or_code}/related`
- `CartContext.jsx` & `cartService.js`:
  - `GET /api/v1/cart`
  - `POST /api/v1/cart/items`
  - `PATCH /api/v1/cart/items/{item_id}`
  - `DELETE /api/v1/cart/items/{item_id}`
  - `DELETE /api/v1/cart`
  - Supports guest localStorage cart seamlessly and syncs/merges to persistent DB cart upon login.
- `WishlistContext.jsx` & `wishlistService.js`:
  - `GET /api/v1/wishlist`
  - `POST /api/v1/wishlist/items`
  - `DELETE /api/v1/wishlist/items/{product_id}`
  - `POST /api/v1/wishlist/items/{product_id}/move-to-cart`
- `orderService.js` & `paymentService.js`:
  - `POST /api/v1/orders` (server-side price/coupon/shipping/inventory validation inside DB transaction)
  - `GET /api/v1/orders`, `GET /api/v1/orders/{order_id}`, `POST /api/v1/orders/{order_id}/cancel`, `POST /api/v1/orders/{order_id}/return`
  - `POST /api/v1/payments/create-order` (Razorpay test order / COD initialization)
  - `POST /api/v1/payments/verify` (HMAC-SHA256 signature verification + idempotent transaction commit)
  - `POST /api/v1/payments/webhook` (Razorpay webhook verification)
- Additional Endpoints:
  - `GET/POST /api/v1/reviews` (`GET /api/v1/products/{id}/reviews`)
  - `GET/POST /api/v1/coupons/validate`
  - `POST /api/v1/uploads/image` (local storage + cloud storage provider interface)
  - `GET /api/v1/admin/*` (stats, sales reports, brands, categories, products, variants, inventory, customers, orders, coupons, returns)

## 2. Database Schema (`the_drip_vault`) — 24 Tables
- **User Management:** `user_roles`, `users`, `user_addresses`
- **Brand Management:** `brands`, `brand_categories`
- **Product Management:** `categories`, `products`, `product_variants`, `product_images`, `inventory`
- **Shopping System:** `carts`, `cart_items`, `wishlists`, `wishlist_items`
- **Order Management:** `orders`, `order_items`, `order_status_history`
- **Payment Management:** `payments`, `payment_transactions`
- **Additional Features:** `coupons`, `reviews`, `notifications`, `returns`, `shipping_methods`

## 3. Data Shape Compatibility with Existing React Components
Product payloads preserve frontend fields (`id`, `code`, `slug`, `name`, `brand`, `brandSlug`, `category`, `categorySlug`, `description`, `price`, `discount`, `images`, `sizes`, `colors`, `variants`, `stockStatus`, `stockQuantity`, `rating`, `reviewCount`, `isFeatured`, `isTrending`, `isNewArrival`, `isBestSeller`, `popularity`, `collection`, `specifications`) so existing UI components work with zero visual changes.
