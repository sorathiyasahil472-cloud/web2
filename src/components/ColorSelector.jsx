export default function ColorSelector({ colors = [], selectedColor, onSelect }) {
  if (!colors.length) return null;

  return (
    <div className="selector-block">
      <div className="selector-block__header">
        <span>Colorway</span>
        <span className="selector-block__value">{selectedColor}</span>
      </div>
      <div className="color-selector__grid">
        {colors.map((color) => (
          <button
            key={color.name}
            type="button"
            className={`color-selector__btn ${
              selectedColor === color.name ? 'color-selector__btn--active' : ''
            }`}
            onClick={() => onSelect(color.name)}
          >
            <span
              className="color-selector__dot"
              style={{ backgroundColor: color.hex }}
            />
            <span>{color.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
