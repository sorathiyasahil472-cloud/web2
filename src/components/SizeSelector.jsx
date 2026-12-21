export default function SizeSelector({ sizes = [], selectedSize, onSelect }) {
  if (!sizes.length) return null;

  return (
    <div className="selector-block">
      <div className="selector-block__header">
        <span>Select Size</span>
        <span className="selector-block__value">{selectedSize}</span>
      </div>
      <div className="size-selector__grid">
        {sizes.map((size) => (
          <button
            key={size}
            type="button"
            className={`size-selector__btn ${
              selectedSize === size ? 'size-selector__btn--active' : ''
            }`}
            onClick={() => onSelect(size)}
          >
            {size}
          </button>
        ))}
      </div>
    </div>
  );
}
