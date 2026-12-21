import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ShieldCheck, Star, Truck } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import ImageGallery from '../components/ImageGallery';
import PriceDisplay from '../components/PriceDisplay';
import SizeSelector from '../components/SizeSelector';
import ColorSelector from '../components/ColorSelector';
import QuantitySelector from '../components/QuantitySelector';
import WishlistButton from '../components/WishlistButton';
import ProductGrid from '../components/ProductGrid';
import EmptyState from '../components/EmptyState';
import LoadingSpinner from '../components/LoadingSpinner';
import { productService } from '../services/productService';
import { useCart } from '../hooks/useCart';

export default function ProductDetailsPage() {
  const { id } = useParams();
  const { addToCart } = useCart();
  const [product, setProduct] = useState(null);
  const [related, setRelated] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedSize, setSelectedSize] = useState('');
  const [selectedColor, setSelectedColor] = useState('');
  const [quantity, setQuantity] = useState(1);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      const item = await productService.getProductById(id);
      if (!active) return;
      setProduct(item);
      if (item) {
        setSelectedSize(item.sizes?.[0] || 'One Size');
        setSelectedColor(item.colors?.[0]?.name || 'Default');
        setQuantity(1);
        const rel = await productService.getRelatedProducts(item, 4);
        if (active) setRelated(rel);
      }
      setLoading(false);
    }
    load();
    return () => {
      active = false;
    };
  }, [id]);

  if (loading) {
    return (
      <section className="section">
        <div className="container">
          <LoadingSpinner />
        </div>
      </section>
    );
  }

  if (!product) {
    return (
      <section className="section">
        <div className="container">
          <EmptyState
            title="Piece Not Found"
            description="This archive reference is unavailable or has been moved."
            actionLabel="Return to Shop"
            actionTo="/shop"
          />
        </div>
      </section>
    );
  }

  const isOutOfStock = product.stockStatus === 'Out of Stock';

  const handleAddToBag = () => {
    addToCart(product, {
      size: selectedSize,
      color: selectedColor,
      quantity,
    });
  };

  return (
    <section className="section">
      <div className="container">
        <Breadcrumb
          items={[
            { label: 'Shop', to: '/shop' },
            { label: product.brand, to: `/brands/${product.brandSlug}` },
            { label: product.name },
          ]}
        />

        <div className="pdp-grid">
          <ImageGallery
            images={product.images}
            alt={product.name}
            brand={product.brand}
          />

          <div className="pdp-info">
            <div>
              <Link
                to={`/brands/${product.brandSlug}`}
                className="pdp-info__brand"
              >
                {product.brand} &bull; {product.category}
              </Link>
              <h1 className="pdp-info__title" style={{ marginTop: '0.4rem' }}>
                {product.name}
              </h1>
            </div>

            <div className="pdp-info__rating">
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                <Star size={14} fill="currentColor" />
                <strong>{product.rating}</strong> ({product.reviewCount} reviews)
              </span>
              <span>&bull;</span>
              <span
                style={{
                  color:
                    product.stockStatus === 'Low Stock'
                      ? 'var(--color-warning)'
                      : 'var(--color-success)',
                  fontWeight: 600,
                }}
              >
                {product.stockStatus}
              </span>
            </div>

            <PriceDisplay
              price={product.price}
              discount={product.discount}
              size="lg"
            />

            <p style={{ color: 'var(--color-ink-secondary)', fontSize: '0.9375rem' }}>
              {product.description}
            </p>

            <ColorSelector
              colors={product.colors}
              selectedColor={selectedColor}
              onSelect={setSelectedColor}
            />

            <SizeSelector
              sizes={product.sizes}
              selectedSize={selectedSize}
              onSelect={setSelectedSize}
            />

            <div className="selector-block">
              <div className="selector-block__header">
                <span>Quantity</span>
              </div>
              <div>
                <QuantitySelector quantity={quantity} onChange={setQuantity} />
              </div>
            </div>

            <div className="pdp-info__actions">
              <button
                type="button"
                className="btn btn--primary"
                onClick={handleAddToBag}
                disabled={isOutOfStock}
              >
                {isOutOfStock ? 'Out of Stock' : 'Add to Shopping Bag'}
              </button>
              <WishlistButton
                productId={product.id}
                productName={product.name}
                variant="labeled"
              />
            </div>

            <div
              style={{
                display: 'flex',
                flexDirection: 'column',
                gap: '0.55rem',
                padding: '1rem',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                fontSize: '0.8125rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <ShieldCheck size={16} />
                <span>Authenticated by THE DRIP VAULT Verification Team</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <Truck size={16} />
                <span>Complimentary express shipping on orders over $300</span>
              </div>
            </div>

            {product.specifications?.length > 0 && (
              <div className="pdp-specs">
                <span className="eyebrow">Specifications</span>
                {product.specifications.map((spec) => (
                  <div key={spec.label} className="pdp-specs__row">
                    <span className="pdp-specs__key">{spec.label}</span>
                    <span>{spec.value}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Related Products */}
        {related.length > 0 && (
          <div style={{ marginTop: '5rem' }}>
            <div className="section-header">
              <div>
                <span className="eyebrow">Curated Pairings</span>
                <h2 className="section-header__title">You May Also Consider</h2>
              </div>
              <Link to="/shop" className="section-header__link">
                Explore Archive
              </Link>
            </div>
            <ProductGrid products={related} />
          </div>
        )}
      </div>
    </section>
  );
}
