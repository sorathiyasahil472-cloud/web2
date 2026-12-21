import { useMemo, useState } from 'react';
import { useParams } from 'react-router-dom';
import { SlidersHorizontal } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import ProductGrid from '../components/ProductGrid';
import FilterSidebar from '../components/FilterSidebar';
import SortDropdown from '../components/SortDropdown';
import EmptyState from '../components/EmptyState';
import { useCatalog } from '../hooks/useCatalog';
import { getDiscountedPrice } from '../utils/formatters';
import { handleImageError } from '../utils/imageFallback';

export default function BrandDetailsPage() {
  const { slug } = useParams();
  const { brands, products, categories } = useCatalog();
  const [sort, setSort] = useState('popularity');
  const [activeCollection, setActiveCollection] = useState('');
  const [mobileFilterOpen, setMobileFilterOpen] = useState(false);
  const [filters, setFilters] = useState({
    category: '',
    brands: [],
    minPrice: '',
    maxPrice: '',
    sizes: [],
    colors: [],
  });

  const brand = brands.find((b) => b.slug === slug);

  const brandProducts = useMemo(
    () => products.filter((p) => p.brandSlug === slug),
    [products, slug]
  );

  const availableSizes = useMemo(
    () => Array.from(new Set(brandProducts.flatMap((p) => p.sizes || []))),
    [brandProducts]
  );

  const availableColors = useMemo(
    () =>
      Array.from(
        new Set(brandProducts.flatMap((p) => (p.colors || []).map((c) => c.name)))
      ),
    [brandProducts]
  );

  const filteredProducts = useMemo(() => {
    return brandProducts
      .filter((p) => {
        if (activeCollection && p.collection !== activeCollection) return false;
        if (filters.category && p.categorySlug !== filters.category) return false;
        const effective = getDiscountedPrice(p.price, p.discount);
        if (filters.minPrice !== '' && effective < Number(filters.minPrice))
          return false;
        if (filters.maxPrice !== '' && effective > Number(filters.maxPrice))
          return false;
        if (
          filters.sizes.length &&
          !p.sizes.some((s) => filters.sizes.includes(s))
        )
          return false;
        if (
          filters.colors.length &&
          !p.colors.some((c) => filters.colors.includes(c.name))
        )
          return false;
        return true;
      })
      .sort((a, b) => {
        const priceA = getDiscountedPrice(a.price, a.discount);
        const priceB = getDiscountedPrice(b.price, b.discount);
        switch (sort) {
          case 'price-asc':
            return priceA - priceB;
          case 'price-desc':
            return priceB - priceA;
          case 'newest':
            return Number(b.isNewArrival) - Number(a.isNewArrival);
          case 'discount':
            return (b.discount || 0) - (a.discount || 0);
          default:
            return (b.popularity || 0) - (a.popularity || 0);
        }
      });
  }, [brandProducts, activeCollection, filters, sort]);

  const handleFilterChange = (key, val) => {
    setFilters((prev) => ({ ...prev, [key]: val }));
  };

  const resetFilters = () => {
    setActiveCollection('');
    setFilters({
      category: '',
      brands: [],
      minPrice: '',
      maxPrice: '',
      sizes: [],
      colors: [],
    });
  };

  if (!brand) {
    return (
      <section className="section">
        <div className="container">
          <EmptyState
            title="Brand House Not Found"
            description="The requested brand archive could not be located in THE DRIP VAULT."
            actionLabel="Browse All Brands"
            actionTo="/brands"
          />
        </div>
      </section>
    );
  }

  return (
    <div>
      {/* Brand Banner */}
      <section className="brand-banner">
        <img
          src={brand.bannerImage}
          alt={brand.name}
          className="brand-banner__img"
          onError={(e) => handleImageError(e, brand.name, brand.origin)}
        />
        <div className="container brand-banner__content">
          <Breadcrumb
            items={[
              { label: 'Brands', to: '/brands' },
              { label: brand.name },
            ]}
          />
          <span className="eyebrow" style={{ color: '#d4d4d4' }}>
            {brand.monogram} &bull; {brand.origin}
          </span>
          <h1 className="brand-banner__title">{brand.name}</h1>
          <p style={{ maxWidth: '62ch', color: '#e5e5e5', fontSize: '0.95rem' }}>
            {brand.description}
          </p>
          <div className="brand-banner__meta">
            <span>Established {brand.founded}</span>
            <span>{brandProducts.length} Available Pieces</span>
          </div>

          {brand.collections?.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginTop: '1.25rem' }}>
              <button
                type="button"
                className={`btn btn--sm ${
                  !activeCollection ? 'btn--inverse' : 'btn--ghost'
                }`}
                style={
                  activeCollection
                    ? { color: '#fff', borderColor: '#525252' }
                    : undefined
                }
                onClick={() => setActiveCollection('')}
              >
                All Collections
              </button>
              {brand.collections.map((col) => (
                <button
                  key={col}
                  type="button"
                  className={`btn btn--sm ${
                    activeCollection === col ? 'btn--inverse' : 'btn--ghost'
                  }`}
                  style={
                    activeCollection !== col
                      ? { color: '#fff', borderColor: '#525252' }
                      : undefined
                  }
                  onClick={() => setActiveCollection(col)}
                >
                  {col}
                </button>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Brand Catalog */}
      <section className="section">
        <div className="container">
          <div className="shop-layout">
            <div
              className={`shop-sidebar-wrap ${
                mobileFilterOpen ? 'shop-sidebar-wrap--open' : ''
              }`}
            >
              <FilterSidebar
                categories={categories}
                brands={brands}
                sizes={availableSizes}
                colors={availableColors}
                filters={filters}
                onFilterChange={handleFilterChange}
                onReset={resetFilters}
                hideBrandFilter
              />
            </div>

            <div>
              <div className="shop-toolbar">
                <span className="shop-toolbar__count">
                  {filteredProducts.length}{' '}
                  {filteredProducts.length === 1 ? 'Piece' : 'Pieces'} in{' '}
                  {brand.name}
                </span>
                <div className="shop-toolbar__actions">
                  <button
                    type="button"
                    className="btn btn--ghost btn--sm mobile-filter-toggle"
                    onClick={() => setMobileFilterOpen((prev) => !prev)}
                  >
                    <SlidersHorizontal size={14} />
                    <span>{mobileFilterOpen ? 'Hide Filters' : 'Filters'}</span>
                  </button>
                  <SortDropdown value={sort} onChange={setSort} />
                </div>
              </div>

              {filteredProducts.length > 0 ? (
                <ProductGrid products={filteredProducts} columns={3} />
              ) : (
                <EmptyState
                  title="No Matching Pieces"
                  description="Adjust or reset your active filters to view more pieces from this house."
                  actionLabel="Reset Filters"
                  onAction={resetFilters}
                />
              )}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
