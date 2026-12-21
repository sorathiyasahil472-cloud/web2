import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, X } from 'lucide-react';
import { useCatalog } from '../hooks/useCatalog';
import { useDebounce } from '../hooks/useDebounce';
import { formatPrice, getDiscountedPrice } from '../utils/formatters';
import { handleImageError } from '../utils/imageFallback';

export default function SearchBar({
  initialValue = '',
  placeholder = 'Search brands, pieces, references...',
  variant = 'underline',
  onSearchSubmit,
}) {
  const [query, setQuery] = useState(initialValue);
  const [open, setOpen] = useState(false);
  const debouncedQuery = useDebounce(query, 180);
  const { products, brands } = useCatalog();
  const navigate = useNavigate();
  const containerRef = useRef(null);

  useEffect(() => {
    setQuery(initialValue);
  }, [initialValue]);

  useEffect(() => {
    const handleOutside = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  const suggestions = useMemo(() => {
    const q = debouncedQuery.trim().toLowerCase();
    if (!q) return { products: [], brands: [] };
    return {
      brands: brands
        .filter((b) => b.name.toLowerCase().includes(q))
        .slice(0, 3),
      products: products
        .filter(
          (p) =>
            p.name.toLowerCase().includes(q) ||
            p.brand.toLowerCase().includes(q) ||
            p.category.toLowerCase().includes(q)
        )
        .slice(0, 5),
    };
  }, [debouncedQuery, products, brands]);

  const handleSubmit = (e) => {
    e.preventDefault();
    setOpen(false);
    const trimmed = query.trim();
    if (onSearchSubmit) {
      onSearchSubmit(trimmed);
      return;
    }
    navigate(trimmed ? `/search?q=${encodeURIComponent(trimmed)}` : '/search');
  };

  const hasSuggestions =
    open &&
    query.trim().length > 0 &&
    (suggestions.products.length > 0 || suggestions.brands.length > 0);

  return (
    <div ref={containerRef} style={{ position: 'relative', width: '100%' }}>
      <form
        onSubmit={handleSubmit}
        className={`search-bar ${variant === 'boxed' ? 'search-bar--boxed' : ''}`}
        role="search"
      >
        <Search size={15} className="search-bar__icon" aria-hidden="true" />
        <input
          type="search"
          className="search-bar__input"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          placeholder={placeholder}
          aria-label="Search products and brands"
        />
        {query && (
          <button
            type="button"
            className="search-bar__clear"
            onClick={() => {
              setQuery('');
              if (onSearchSubmit) onSearchSubmit('');
            }}
            aria-label="Clear search"
          >
            <X size={14} />
          </button>
        )}
      </form>

      {hasSuggestions && (
        <div className="search-bar__suggestions">
          {suggestions.brands.map((brand) => (
            <button
              key={brand.id}
              type="button"
              className="search-bar__suggestion-item"
              onClick={() => {
                setOpen(false);
                navigate(`/brands/${brand.slug}`);
              }}
            >
              <div className="search-bar__suggestion-meta">
                <span className="search-bar__suggestion-brand">Brand House</span>
                <span className="search-bar__suggestion-name">{brand.name}</span>
              </div>
            </button>
          ))}
          {suggestions.products.map((product) => (
            <button
              key={product.id}
              type="button"
              className="search-bar__suggestion-item"
              onClick={() => {
                setOpen(false);
                navigate(`/product/${product.id}`);
              }}
            >
              <img
                src={product.images?.[0]}
                alt={product.name}
                className="search-bar__suggestion-thumb"
                onError={(e) => handleImageError(e, product.brand, product.name)}
              />
              <div className="search-bar__suggestion-meta">
                <span className="search-bar__suggestion-brand">
                  {product.brand} —{' '}
                  {formatPrice(
                    getDiscountedPrice(product.price, product.discount)
                  )}
                </span>
                <span className="search-bar__suggestion-name">
                  {product.name}
                </span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
