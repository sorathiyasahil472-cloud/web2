import { Link } from 'react-router-dom';
import PriceDisplay from './PriceDisplay';
import WishlistButton from './WishlistButton';
import { useCart } from '../hooks/useCart';
import { handleImageError } from '../utils/imageFallback';

export default function ProductCard({ product }) {
  const { addToCart } = useCart();
  const isOutOfStock = product.stockStatus === 'Out of Stock';

  const handleQuickAdd = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (isOutOfStock) return;
    addToCart(product, {
      size: product.sizes?.[0],
      color: product.colors?.[0]?.name,
      quantity: 1,
    });
  };

  return (
    <article className="product-card">
      <div className="product-card__media">
        <Link to={`/product/${product.id}`} aria-label={product.name}>
          <img
            src={product.images?.[0]}
            alt={product.name}
            className="product-card__img"
            loading="lazy"
            onError={(e) => handleImageError(e, product.brand, product.name)}
          />
        </Link>

        <div className="product-card__badges">
          {product.isNewArrival && <span className="badge badge--light">New</span>}
          {product.discount > 0 && (
            <span className="badge badge--sale">-{product.discount}%</span>
          )}
        </div>

        <div className="product-card__wishlist">
          <WishlistButton productId={product.id} productName={product.name} />
        </div>

        <div className="product-card__quick-add">
          <button
            type="button"
            className="btn btn--primary btn--sm btn--full"
            onClick={handleQuickAdd}
            disabled={isOutOfStock}
          >
            {isOutOfStock ? 'Sold Out' : 'Quick Add'}
          </button>
        </div>
      </div>

      <div className="product-card__body">
        <Link to={`/brands/${product.brandSlug}`} className="product-card__brand">
          {product.brand}
        </Link>
        <Link to={`/product/${product.id}`} className="product-card__title">
          {product.name}
        </Link>
        <div className="product-card__meta-row">
          <PriceDisplay price={product.price} discount={product.discount} />
          {product.colors?.length > 0 && (
            <div className="product-card__swatches" aria-label="Available colors">
              {product.colors.slice(0, 3).map((color) => (
                <span
                  key={color.name}
                  className="product-card__swatch"
                  style={{ backgroundColor: color.hex }}
                  title={color.name}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </article>
  );
}
