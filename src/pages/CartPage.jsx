import { Link } from 'react-router-dom';
import { ShoppingBag, ArrowRight } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import CartItem from '../components/CartItem';
import EmptyState from '../components/EmptyState';
import { useCart } from '../hooks/useCart';
import { formatPrice } from '../utils/formatters';

export default function CartPage() {
  const {
    items,
    subtotal,
    discountSavings,
    shipping,
    estimatedTotal,
    totalCount,
    updateQuantity,
    removeFromCart,
  } = useCart();

  return (
    <section className="section">
      <div className="container">
        <Breadcrumb items={[{ label: 'Shopping Bag' }]} />

        <div className="section-header">
          <div>
            <span className="eyebrow">Your Selection</span>
            <h1 className="section-header__title">
              Shopping Bag ({totalCount})
            </h1>
          </div>
          <Link to="/shop" className="section-header__link">
            Continue Shopping
          </Link>
        </div>

        {items.length === 0 ? (
          <EmptyState
            icon={ShoppingBag}
            title="Your Shopping Bag is Empty"
            description="Explore curated luxury streetwear, archival sneakers, and Swiss watches across eight houses."
            actionLabel="Explore The Vault"
            actionTo="/shop"
          />
        ) : (
          <div className="two-col-checkout">
            <div>
              {items.map((item) => (
                <CartItem
                  key={item.lineKey}
                  item={item}
                  onUpdateQuantity={updateQuantity}
                  onRemove={removeFromCart}
                />
              ))}
            </div>

            <aside className="summary-card" aria-label="Order summary">
              <h2 className="summary-card__title">Order Summary</h2>

              <div className="summary-row">
                <span>Subtotal</span>
                <span>{formatPrice(subtotal)}</span>
              </div>

              {discountSavings > 0 && (
                <div className="summary-row" style={{ color: 'var(--color-sale)' }}>
                  <span>Archive Discount</span>
                  <span>-{formatPrice(discountSavings)}</span>
                </div>
              )}

              <div className="summary-row">
                <span>Express Courier</span>
                <span>
                  {shipping === 0 ? 'Complimentary' : formatPrice(shipping)}
                </span>
              </div>

              <div className="summary-row summary-row--total">
                <span>Estimated Total</span>
                <span>{formatPrice(estimatedTotal)}</span>
              </div>

              <Link
                to="/checkout"
                className="btn btn--primary btn--full"
                style={{ marginTop: '1.5rem' }}
              >
                <span>Proceed to Checkout</span>
                <ArrowRight size={15} />
              </Link>

              <p
                style={{
                  marginTop: '0.85rem',
                  fontSize: '0.75rem',
                  color: 'var(--color-ink-muted)',
                  textAlign: 'center',
                }}
              >
                Complimentary insured shipping on orders above $300.
              </p>
            </aside>
          </div>
        )}
      </div>
    </section>
  );
}
