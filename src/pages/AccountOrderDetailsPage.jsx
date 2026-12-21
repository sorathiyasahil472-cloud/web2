import { Link, useParams } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import EmptyState from '../components/EmptyState';
import { useAuth } from '../hooks/useAuth';
import { formatDate, formatPrice } from '../utils/formatters';
import { handleImageError } from '../utils/imageFallback';

export default function AccountOrderDetailsPage() {
  const { orderId } = useParams();
  const { orders } = useAuth();
  const order = orders.find((o) => o.id === orderId);

  if (!order) {
    return (
      <EmptyState
        title="Order Not Found"
        description="We could not locate the requested order reference."
        actionLabel="Back to My Orders"
        actionTo="/account/orders"
      />
    );
  }

  return (
    <div className="account-card">
      <Link
        to="/account/orders"
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.4rem',
          fontSize: '0.75rem',
          letterSpacing: '0.12em',
          textTransform: 'uppercase',
          marginBottom: '1.25rem',
        }}
      >
        <ArrowLeft size={14} />
        <span>Back to My Orders</span>
      </Link>

      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '1rem',
          paddingBottom: '1.25rem',
          borderBottom: '1px solid var(--color-border)',
          marginBottom: '1.5rem',
        }}
      >
        <div>
          <span className="eyebrow">Order Reference</span>
          <h2 className="display-title" style={{ fontSize: '1.85rem', marginTop: '0.25rem' }}>
            {order.id}
          </h2>
          <p style={{ fontSize: '0.8125rem', color: 'var(--color-ink-muted)' }}>
            Placed on {formatDate(order.createdAt)} &bull; Paid via{' '}
            {order.paymentMethod}
          </p>
        </div>
        <span className="badge" style={{ alignSelf: 'flex-start' }}>
          {order.status}
        </span>
      </div>

      {/* Items */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.75rem' }}>
        {order.items?.map((item, idx) => (
          <div
            key={`${item.productId}-${idx}`}
            style={{
              display: 'grid',
              gridTemplateColumns: '64px 1fr auto',
              gap: '1rem',
              alignItems: 'center',
              paddingBottom: '1rem',
              borderBottom: '1px solid var(--color-border)',
            }}
          >
            <img
              src={item.image}
              alt={item.name}
              style={{ width: '64px', height: '84px', objectFit: 'cover', background: 'var(--color-surface)' }}
              onError={(e) => handleImageError(e, item.brand, item.name)}
            />
            <div>
              <span className="eyebrow">{item.brand}</span>
              <div style={{ fontWeight: 500 }}>{item.name}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                Size: {item.size} &bull; Color: {item.color} &bull; Qty:{' '}
                {item.quantity}
              </div>
            </div>
            <strong>{formatPrice(item.unitPrice * item.quantity)}</strong>
          </div>
        ))}
      </div>

      {/* Address & Totals */}
      <div className="form-grid-2">
        <div style={{ border: '1px solid var(--color-border)', padding: '1rem' }}>
          <span className="eyebrow">Shipping Destination</span>
          <div style={{ marginTop: '0.5rem', fontSize: '0.875rem', lineHeight: 1.6 }}>
            <strong>{order.shippingAddress?.fullName}</strong>
            <div>{order.shippingAddress?.line1}</div>
            <div>
              {order.shippingAddress?.city}, {order.shippingAddress?.state}{' '}
              {order.shippingAddress?.postalCode}
            </div>
            <div>{order.shippingAddress?.country}</div>
          </div>
        </div>

        <div style={{ border: '1px solid var(--color-border)', padding: '1rem' }}>
          <span className="eyebrow">Financial Summary</span>
          <div className="summary-row" style={{ marginTop: '0.5rem' }}>
            <span>Subtotal</span>
            <span>{formatPrice(order.subtotal)}</span>
          </div>
          {order.discountSavings > 0 && (
            <div className="summary-row" style={{ color: 'var(--color-sale)' }}>
              <span>Discount</span>
              <span>-{formatPrice(order.discountSavings)}</span>
            </div>
          )}
          <div className="summary-row">
            <span>Shipping</span>
            <span>
              {order.shipping === 0 ? 'Complimentary' : formatPrice(order.shipping)}
            </span>
          </div>
          <div className="summary-row summary-row--total">
            <span>Total</span>
            <span>{formatPrice(order.total)}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
