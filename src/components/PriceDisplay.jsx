import { formatPrice, getDiscountedPrice } from '../utils/formatters';

export default function PriceDisplay({ price, discount = 0, size = 'md' }) {
  const hasDiscount = Number(discount) > 0;
  const finalPrice = getDiscountedPrice(price, discount);

  return (
    <div className={`price-display ${size === 'lg' ? 'price-display--lg' : ''}`}>
      <span
        className={`price-display__current ${
          hasDiscount ? 'price-display__current--sale' : ''
        }`}
      >
        {formatPrice(finalPrice)}
      </span>
      {hasDiscount && (
        <>
          <span className="price-display__original">{formatPrice(price)}</span>
          <span className="price-display__discount">-{discount}%</span>
        </>
      )}
    </div>
  );
}
