import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { CheckCircle2, CreditCard, ShieldCheck, Truck } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import EmptyState from '../components/EmptyState';
import { useCart } from '../hooks/useCart';
import { useAuth } from '../hooks/useAuth';
import { USE_MOCK_DATA, extractApiError } from '../services/apiClient';
import { orderService } from '../services/orderService';
import { formatPrice, getDiscountedPrice } from '../utils/formatters';
import {
  validateEmail,
  validatePhone,
  validatePostalCode,
  validateRequired,
} from '../utils/validators';

export default function CheckoutPage() {
  const {
    items,
    subtotal,
    discountSavings,
    shipping,
    estimatedTotal,
    clearCart,
    showToast,
  } = useCart();
  const { user, isAuthenticated, addresses, placeOrder, refreshOrders } = useAuth();
  const navigate = useNavigate();

  const defaultAddr = addresses.find((a) => a.isDefault) || addresses[0];

  const [shippingForm, setShippingForm] = useState({
    fullName: defaultAddr?.fullName || user?.name || '',
    email: user?.email || '',
    phone: defaultAddr?.phone || user?.phone || '',
    line1: defaultAddr?.line1 || '',
    city: defaultAddr?.city || '',
    state: defaultAddr?.state || '',
    postalCode: defaultAddr?.postalCode || '',
    country: defaultAddr?.country || 'United States',
  });

  const [sameAsShipping, setSameAsShipping] = useState(true);
  const [billingForm, setBillingForm] = useState({
    fullName: '',
    line1: '',
    city: '',
    postalCode: '',
    country: 'United States',
  });
  const [paymentMethod, setPaymentMethod] = useState('Razorpay');
  const [couponCode, setCouponCode] = useState('');
  const [couponPreview, setCouponPreview] = useState(null);
  const [couponError, setCouponError] = useState('');
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [confirmedOrder, setConfirmedOrder] = useState(null);

  const validateCheckout = () => {
    const next = {};
    if (!validateRequired(shippingForm.fullName))
      next.fullName = 'Full name is required.';
    if (!validateEmail(shippingForm.email))
      next.email = 'Valid email is required.';
    if (!validatePhone(shippingForm.phone))
      next.phone = 'Valid contact phone is required.';
    if (!validateRequired(shippingForm.line1))
      next.line1 = 'Street address is required.';
    if (!validateRequired(shippingForm.city))
      next.city = 'City is required.';
    if (!validatePostalCode(shippingForm.postalCode))
      next.postalCode = 'Valid postal code is required.';

    if (!sameAsShipping) {
      if (!validateRequired(billingForm.fullName))
        next.billingFullName = 'Billing name is required.';
      if (!validateRequired(billingForm.line1))
        next.billingLine1 = 'Billing address is required.';
      if (!validateRequired(billingForm.city))
        next.billingCity = 'Billing city is required.';
      if (!validatePostalCode(billingForm.postalCode))
        next.billingPostalCode = 'Valid billing postal code is required.';
    }
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleApplyCoupon = async () => {
    setCouponError('');
    if (!couponCode.trim()) return;
    try {
      const result = await orderService.validateCoupon(
        couponCode.trim(),
        Math.max(0, subtotal - discountSavings)
      );
      setCouponPreview(result);
      showToast(`Coupon ${result.code} applied`);
    } catch (err) {
      setCouponPreview(null);
      setCouponError(extractApiError(err, 'Invalid coupon code.'));
    }
  };

  const handlePlaceOrder = async (e) => {
    e.preventDefault();
    if (!USE_MOCK_DATA && !isAuthenticated) {
      navigate('/login', { state: { from: '/checkout' } });
      return;
    }
    if (!validateCheckout()) return;
    setSubmitting(true);
    setErrors({});
    try {
      const created = await placeOrder({
        paymentMethod,
        couponCode: couponPreview?.code || undefined,
        subtotal,
        discountSavings,
        shipping,
        total: estimatedTotal,
        shippingAddress: shippingForm,
        billingAddress: sameAsShipping ? shippingForm : billingForm,
        items: items.map((item) => ({
          productId: item.productId,
          variantId: item.variantId,
          name: item.name,
          brand: item.brand,
          size: item.size,
          color: item.color,
          quantity: item.quantity,
          unitPrice: getDiscountedPrice(item.price, item.discount),
          image: item.image,
        })),
      });

      if (!USE_MOCK_DATA) {
        const paymentOrder = await orderService.createPaymentOrder({
          order_id: created.id,
          provider: paymentMethod,
        });

        if (
          paymentMethod === 'Razorpay' &&
          typeof window !== 'undefined' &&
          window.Razorpay &&
          !paymentOrder?.testMode
        ) {
          const rzp = new window.Razorpay({
            key: paymentOrder.keyId,
            amount: Math.round(paymentOrder.amount * 100),
            currency: paymentOrder.currency,
            name: 'THE DRIP VAULT',
            description: `Order ${created.id}`,
            order_id: paymentOrder.providerOrderId,
            handler: async (resp) => {
              await orderService.verifyPayment({
                order_id: created.id,
                razorpay_order_id: resp.razorpay_order_id,
                razorpay_payment_id: resp.razorpay_payment_id,
                razorpay_signature: resp.razorpay_signature,
              });
              await refreshOrders();
            },
          });
          rzp.open();
        }
      }

      await clearCart();
      setConfirmedOrder(created);
      showToast(`Order ${created.id} placed`);
    } catch (err) {
      setErrors({
        submit: extractApiError(err, 'Unable to place order. Please review your details.'),
      });
    } finally {
      setSubmitting(false);
    }
  };

  if (confirmedOrder) {
    return (
      <section className="section">
        <div className="container" style={{ maxWidth: '680px' }}>
          <div className="account-card" style={{ textAlign: 'center', padding: '3rem 2rem' }}>
            <CheckCircle2
              size={44}
              strokeWidth={1.5}
              style={{ marginInline: 'auto', marginBottom: '1rem', color: 'var(--color-success)' }}
            />
            <span className="eyebrow">Order Registered</span>
            <h1 className="display-title" style={{ fontSize: '2.25rem', marginBlock: '0.5rem 0.75rem' }}>
              Thank You for Your Order
            </h1>
            <p style={{ color: 'var(--color-ink-secondary)', marginBottom: '1.5rem' }}>
              Reference <strong>{confirmedOrder.id}</strong> ({confirmedOrder.status}) has been registered
              with THE DRIP VAULT dispatch team via {confirmedOrder.paymentMethod}.
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
              <Link
                to={`/account/orders/${confirmedOrder.id}`}
                className="btn btn--primary"
              >
                View Order Details
              </Link>
              <Link to="/shop" className="btn btn--secondary">
                Continue Exploring
              </Link>
            </div>
          </div>
        </div>
      </section>
    );
  }

  if (items.length === 0) {
    return (
      <section className="section">
        <div className="container">
          <Breadcrumb items={[{ label: 'Checkout' }]} />
          <EmptyState
            title="Nothing to Check Out"
            description="Add pieces to your shopping bag before proceeding to checkout."
            actionLabel="Browse Shop"
            actionTo="/shop"
          />
        </div>
      </section>
    );
  }

  const couponSavings = couponPreview?.discountAmount || 0;
  const finalDisplayTotal = Math.max(0, estimatedTotal - couponSavings);

  return (
    <section className="section">
      <div className="container">
        <Breadcrumb
          items={[{ label: 'Bag', to: '/cart' }, { label: 'Checkout' }]}
        />

        <div className="section-header">
          <div>
            <span className="eyebrow">Private Client Dispatch</span>
            <h1 className="section-header__title">Checkout</h1>
          </div>
        </div>

        {!USE_MOCK_DATA && !isAuthenticated && (
          <div className="checkout-panel" style={{ marginBottom: '1.5rem' }}>
            <p style={{ marginBottom: '0.75rem' }}>
              Please sign in to place an authenticated order and track dispatch status.
            </p>
            <Link to="/login" state={{ from: '/checkout' }} className="btn btn--primary btn--sm">
              Sign In to Continue
            </Link>
          </div>
        )}

        <form onSubmit={handlePlaceOrder} className="two-col-checkout" noValidate>
          <div>
            {errors.submit && (
              <div className="checkout-panel form-error" role="alert" style={{ marginBottom: '1rem' }}>
                {errors.submit}
              </div>
            )}

            {/* Shipping Information */}
            <div className="checkout-panel">
              <h2 className="checkout-panel__title">1. Shipping Information</h2>
              <div className="form-grid-2">
                <div className="form-field">
                  <label className="form-label" htmlFor="ship-name">Full Name</label>
                  <input
                    id="ship-name"
                    className={`form-input ${errors.fullName ? 'form-input--error' : ''}`}
                    value={shippingForm.fullName}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, fullName: e.target.value })
                    }
                  />
                  {errors.fullName && <span className="form-error">{errors.fullName}</span>}
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="ship-email">Email</label>
                  <input
                    id="ship-email"
                    type="email"
                    className={`form-input ${errors.email ? 'form-input--error' : ''}`}
                    value={shippingForm.email}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, email: e.target.value })
                    }
                  />
                  {errors.email && <span className="form-error">{errors.email}</span>}
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="ship-phone">Phone</label>
                  <input
                    id="ship-phone"
                    className={`form-input ${errors.phone ? 'form-input--error' : ''}`}
                    value={shippingForm.phone}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, phone: e.target.value })
                    }
                  />
                  {errors.phone && <span className="form-error">{errors.phone}</span>}
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="ship-country">Country</label>
                  <input
                    id="ship-country"
                    className="form-input"
                    value={shippingForm.country}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, country: e.target.value })
                    }
                  />
                </div>

                <div className="form-field" style={{ gridColumn: '1 / -1' }}>
                  <label className="form-label" htmlFor="ship-line1">Street Address</label>
                  <input
                    id="ship-line1"
                    className={`form-input ${errors.line1 ? 'form-input--error' : ''}`}
                    value={shippingForm.line1}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, line1: e.target.value })
                    }
                  />
                  {errors.line1 && <span className="form-error">{errors.line1}</span>}
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="ship-city">City</label>
                  <input
                    id="ship-city"
                    className={`form-input ${errors.city ? 'form-input--error' : ''}`}
                    value={shippingForm.city}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, city: e.target.value })
                    }
                  />
                  {errors.city && <span className="form-error">{errors.city}</span>}
                </div>

                <div className="form-field">
                  <label className="form-label" htmlFor="ship-zip">Postal Code</label>
                  <input
                    id="ship-zip"
                    className={`form-input ${errors.postalCode ? 'form-input--error' : ''}`}
                    value={shippingForm.postalCode}
                    onChange={(e) =>
                      setShippingForm({ ...shippingForm, postalCode: e.target.value })
                    }
                  />
                  {errors.postalCode && <span className="form-error">{errors.postalCode}</span>}
                </div>
              </div>
            </div>

            {/* Billing Information */}
            <div className="checkout-panel">
              <h2 className="checkout-panel__title">2. Billing Information</h2>
              <label className="filter-option" style={{ marginBottom: sameAsShipping ? 0 : '1rem' }}>
                <input
                  type="checkbox"
                  checked={sameAsShipping}
                  onChange={(e) => setSameAsShipping(e.target.checked)}
                />
                <span>Billing address is the same as shipping address</span>
              </label>

              {!sameAsShipping && (
                <div className="form-grid-2">
                  <div className="form-field">
                    <label className="form-label" htmlFor="bill-name">Billing Name</label>
                    <input
                      id="bill-name"
                      className={`form-input ${errors.billingFullName ? 'form-input--error' : ''}`}
                      value={billingForm.fullName}
                      onChange={(e) =>
                        setBillingForm({ ...billingForm, fullName: e.target.value })
                      }
                    />
                    {errors.billingFullName && <span className="form-error">{errors.billingFullName}</span>}
                  </div>
                  <div className="form-field">
                    <label className="form-label" htmlFor="bill-line1">Billing Street</label>
                    <input
                      id="bill-line1"
                      className={`form-input ${errors.billingLine1 ? 'form-input--error' : ''}`}
                      value={billingForm.line1}
                      onChange={(e) =>
                        setBillingForm({ ...billingForm, line1: e.target.value })
                      }
                    />
                    {errors.billingLine1 && <span className="form-error">{errors.billingLine1}</span>}
                  </div>
                  <div className="form-field">
                    <label className="form-label" htmlFor="bill-city">City</label>
                    <input
                      id="bill-city"
                      className={`form-input ${errors.billingCity ? 'form-input--error' : ''}`}
                      value={billingForm.city}
                      onChange={(e) =>
                        setBillingForm({ ...billingForm, city: e.target.value })
                      }
                    />
                    {errors.billingCity && <span className="form-error">{errors.billingCity}</span>}
                  </div>
                  <div className="form-field">
                    <label className="form-label" htmlFor="bill-zip">Postal Code</label>
                    <input
                      id="bill-zip"
                      className={`form-input ${errors.billingPostalCode ? 'form-input--error' : ''}`}
                      value={billingForm.postalCode}
                      onChange={(e) =>
                        setBillingForm({ ...billingForm, postalCode: e.target.value })
                      }
                    />
                    {errors.billingPostalCode && <span className="form-error">{errors.billingPostalCode}</span>}
                  </div>
                </div>
              )}
            </div>

            {/* Payment Method Selection */}
            <div className="checkout-panel">
              <h2 className="checkout-panel__title">3. Payment Method</h2>
              <div className="payment-methods">
                {[
                  { id: 'Razorpay', label: 'Razorpay (Card / UPI / Netbanking)', icon: CreditCard },
                  { id: 'Cash on Delivery', label: 'Cash on Delivery (COD)', icon: Truck },
                ].map((method) => {
                  const Icon = method.icon;
                  return (
                    <button
                      key={method.id}
                      type="button"
                      className={`payment-method-card ${
                        paymentMethod === method.id
                          ? 'payment-method-card--active'
                          : ''
                      }`}
                      onClick={() => setPaymentMethod(method.id)}
                    >
                      <Icon size={18} />
                      <strong>{method.label}</strong>
                    </button>
                  );
                })}
              </div>
              <p style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                <ShieldCheck size={14} />
                <span>Server-verified checkout with Razorpay test mode and Cash on Delivery support.</span>
              </p>
            </div>
          </div>

          {/* Order Summary Sidebar */}
          <aside className="summary-card" aria-label="Checkout summary">
            <h2 className="summary-card__title">Order Summary ({items.length})</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', marginBottom: '1.25rem' }}>
              {items.map((item) => {
                const unit = getDiscountedPrice(item.price, item.discount);
                return (
                  <div key={item.lineKey} style={{ display: 'flex', justifyContent: 'space-between', gap: '0.75rem', fontSize: '0.8125rem' }}>
                    <div>
                      <strong>{item.brand}</strong> — {item.name}
                      <div style={{ color: 'var(--color-ink-muted)' }}>
                        {item.size} / {item.color} &times; {item.quantity}
                      </div>
                    </div>
                    <span style={{ whiteSpace: 'nowrap', fontWeight: 600 }}>
                      {formatPrice(unit * item.quantity)}
                    </span>
                  </div>
                );
              })}
            </div>

            {!USE_MOCK_DATA && (
              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
                <input
                  type="text"
                  className="form-input"
                  placeholder="Promo code (e.g. VAULT10)"
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value)}
                  aria-label="Coupon code"
                />
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={handleApplyCoupon}
                >
                  Apply
                </button>
              </div>
            )}
            {couponError && <p className="form-error" style={{ marginBottom: '0.75rem' }}>{couponError}</p>}

            <div className="summary-row">
              <span>Subtotal</span>
              <span>{formatPrice(subtotal)}</span>
            </div>
            {discountSavings > 0 && (
              <div className="summary-row" style={{ color: 'var(--color-sale)' }}>
                <span>Discount</span>
                <span>-{formatPrice(discountSavings)}</span>
              </div>
            )}
            {couponSavings > 0 && (
              <div className="summary-row" style={{ color: 'var(--color-sale)' }}>
                <span>Coupon ({couponPreview.code})</span>
                <span>-{formatPrice(couponSavings)}</span>
              </div>
            )}
            <div className="summary-row">
              <span>Shipping</span>
              <span>{shipping === 0 ? 'Complimentary' : formatPrice(shipping)}</span>
            </div>
            <div className="summary-row summary-row--total">
              <span>Total</span>
              <span>{formatPrice(finalDisplayTotal)}</span>
            </div>

            <button
              type="submit"
              className="btn btn--primary btn--full"
              style={{ marginTop: '1.5rem' }}
              disabled={submitting}
            >
              {submitting ? 'Confirming Order...' : 'Place Order'}
            </button>
          </aside>
        </form>
      </div>
    </section>
  );
}
