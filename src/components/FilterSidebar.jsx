export default function FilterSidebar({
  categories = [],
  brands = [],
  sizes = [],
  colors = [],
  filters,
  onFilterChange,
  onReset,
  hideBrandFilter = false,
}) {
  const toggleArrayValue = (key, val) => {
    const current = filters[key] || [];
    const next = current.includes(val)
      ? current.filter((item) => item !== val)
      : [...current, val];
    onFilterChange(key, next);
  };

  return (
    <aside className="filter-sidebar" aria-label="Product filters">
      <div className="filter-sidebar__header">
        <span className="filter-sidebar__title">Refine Selection</span>
        <button
          type="button"
          className="filter-sidebar__clear"
          onClick={onReset}
        >
          Reset All
        </button>
      </div>

      {/* Category Filter */}
      <div className="filter-group">
        <span className="filter-group__label">Category</span>
        <div className="filter-list">
          <label className="filter-option">
            <input
              type="radio"
              name="category"
              checked={!filters.category}
              onChange={() => onFilterChange('category', '')}
            />
            <span>All Categories</span>
          </label>
          {categories.map((cat) => (
            <label key={cat.slug} className="filter-option">
              <input
                type="radio"
                name="category"
                checked={filters.category === cat.slug}
                onChange={() => onFilterChange('category', cat.slug)}
              />
              <span>{cat.name}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Brand Filter */}
      {!hideBrandFilter && (
        <div className="filter-group">
          <span className="filter-group__label">Brands</span>
          <div className="filter-list">
            {brands.map((brand) => (
              <label key={brand.slug} className="filter-option">
                <input
                  type="checkbox"
                  checked={(filters.brands || []).includes(brand.slug)}
                  onChange={() => toggleArrayValue('brands', brand.slug)}
                />
                <span>{brand.name}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      {/* Price Range Filter */}
      <div className="filter-group">
        <span className="filter-group__label">Price Range (USD)</span>
        <div className="filter-price-inputs">
          <input
            type="number"
            min="0"
            placeholder="Min"
            className="form-input"
            value={filters.minPrice}
            onChange={(e) => onFilterChange('minPrice', e.target.value)}
            aria-label="Minimum price"
          />
          <input
            type="number"
            min="0"
            placeholder="Max"
            className="form-input"
            value={filters.maxPrice}
            onChange={(e) => onFilterChange('maxPrice', e.target.value)}
            aria-label="Maximum price"
          />
        </div>
      </div>

      {/* Size Filter */}
      {sizes.length > 0 && (
        <div className="filter-group">
          <span className="filter-group__label">Size</span>
          <div className="filter-chips">
            {sizes.map((size) => {
              const active = (filters.sizes || []).includes(size);
              return (
                <button
                  key={size}
                  type="button"
                  className={`filter-chip ${active ? 'filter-chip--active' : ''}`}
                  onClick={() => toggleArrayValue('sizes', size)}
                >
                  {size}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Color Filter */}
      {colors.length > 0 && (
        <div className="filter-group" style={{ borderBottom: 'none', marginBottom: 0 }}>
          <span className="filter-group__label">Color</span>
          <div className="filter-chips">
            {colors.map((colorName) => {
              const active = (filters.colors || []).includes(colorName);
              return (
                <button
                  key={colorName}
                  type="button"
                  className={`filter-chip ${active ? 'filter-chip--active' : ''}`}
                  onClick={() => toggleArrayValue('colors', colorName)}
                >
                  {colorName}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </aside>
  );
}
