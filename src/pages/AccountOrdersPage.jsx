import { Link } from 'react-router-dom';
import { Package } from 'lucide-react';
import EmptyState from '../components/EmptyState';
import { useAuth } from '../hooks/useAuth';
import { formatDate, formatPrice } from '../utils/formatters';

export default function AccountOrdersPage() {
  const { orders } = useAuth();

  if (!orders.length) {
    return (
      <EmptyState
        icon={Package}
        title="No Orders Yet"
        description="Orders you place with THE DRIP VAULT will appear here with tracking and details."
        actionLabel="Start Shopping"
        actionTo="/shop"
      />
    );
  }

  return (
    <div className="account-card">
      <span className="eyebrow">Order Archive</span>
      <h2 className="display-title" style={{ fontSize: '1.85rem', marginBlock: '0.35rem 1.25rem' }}>
        My Orders ({orders.length})
      </h2>

      <div>
        {orders.map((order) => (
          <div key={order.id} className="order-row">
            <div>
              <strong>{order.id}</strong>
              <div style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
                {order.items?.length || 0}{' '}
                {order.items?.length === 1 ? 'item' : 'items'}
              </div>
            </div>
            <span>{formatDate(order.createdAt)}</span>
            <span className="badge badge--light" style={{ justifySelf: 'start' }}>
              {order.status}
            </span>
            <strong>{formatPrice(order.total)}</strong>
            <Link
              to={`/account/orders/${order.id}`}
              className="btn btn--ghost btn--sm"
            >
              Details
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
