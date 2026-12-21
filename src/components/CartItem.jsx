import { Link } from 'react-router-dom';
import { Trash2 } from 'lucide-react';
import QuantitySelector from './QuantitySelector';
import { formatPrice, getDiscountedPrice } from '../utils/formatters';
import { handleImageError } from '../utils/imageFallback';

export default function CartItem({ item, onUpdateQuantity, onRemove }) {
  const unitPrice = getDiscountedPrice(item.price, item.discount);
  const lineTotal = unitPrice * item.quantity;

  return (
    <article className="cart-item">
      <Link to={`/product/${item.productId}`} className="cart-item__img-wrap">
        <img
          src={item.image}
          alt={item.name}
          className="cart-item__img"
          onError={(e) => handleImageError(e, item.brand, item.name)}
        />
      </Link>

      <div className="cart-item__info">
        <Link to={`/brands/${item.brandSlug}`} className="cart-item__brand">
          {item.brand}
        </Link>
        <Link to={`/product/${item.productId}`} className="cart-item__title">
          {item.name}
        </Link>
        <span className="cart-item__variant">
          Size: {item.size} &nbsp;/&nbsp; Color: {item.color}
        </span>

        <div className="cart-item__controls">
          <QuantitySelector
            size="sm"
            quantity={item.quantity}
            onChange={(qty) => onUpdateQuantity(item.lineKey, qty)}
          />
          <button
            type="button"
            className="cart-item__remove"
            onClick={() => onRemove(item.lineKey)}
          >
            <Trash2 size={13} />
            <span>Remove</span>
          </button>
        </div>
      </div>

      <div className="cart-item__price">
        <strong>{formatPrice(lineTotal)}</strong>
        {item.quantity > 1 && (
          <span style={{ fontSize: '0.75rem', color: 'var(--color-ink-muted)' }}>
            {formatPrice(unitPrice)} each
          </span>
        )}
      </div>
    </article>
  );
}
