import { Minus, Plus } from 'lucide-react';

export default function QuantitySelector({
  quantity,
  onChange,
  min = 1,
  max = 10,
  size = 'md',
}) {
  return (
    <div className={`qty-selector ${size === 'sm' ? 'qty-selector--sm' : ''}`}>
      <button
        type="button"
        className="qty-selector__btn"
        onClick={() => onChange(Math.max(min, quantity - 1))}
        disabled={quantity <= min}
        aria-label="Decrease quantity"
      >
        <Minus size={14} />
      </button>
      <span className="qty-selector__value" aria-live="polite">
        {quantity}
      </span>
      <button
        type="button"
        className="qty-selector__btn"
        onClick={() => onChange(Math.min(max, quantity + 1))}
        disabled={quantity >= max}
        aria-label="Increase quantity"
      >
        <Plus size={14} />
      </button>
    </div>
  );
}
