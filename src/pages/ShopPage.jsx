import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { SlidersHorizontal } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import FilterSidebar from '../components/FilterSidebar';
import SortDropdown from '../components/SortDropdown';
import ProductGrid from '../components/ProductGrid';
import EmptyState from '../components/EmptyState';
import { useCatalog } from '../hooks/useCatalog';
import { getDiscountedPrice } from '../utils/formatters';

const PAGE_SIZE = 8;

export default function ShopPage() {
  const { products, brands, categories } = useCatalog();
  const [searchParams, setSearchParams] = useSearchParams();
  const [mobileFilterOpen, setMobileFilterOpen] = useState(false);
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  const [sort, setSort] = useState(() => searchParams.get('sort') || 'popularity');
  const [filters, setFilters] = useState(() => ({
    category: searchParams.get('category') || '',
    brands: searchParams.get('brand') ? [searchParams.get('brand')] : [],
    minPrice: '',
    maxPrice: '',
    sizes: [],
    colors: [],
  }));

  useEffect(() => {
    const urlCat = searchParams.get('category') || '';
    const urlBrand = searchParams.get('brand') || '';
    const urlSort = searchParams.get('sort') || 'popularity';
    setFilters((prev) => ({
      ...prev,
      category: urlCat,
      brands: urlBrand ? [urlBrand] : prev.brands,
    }));
    setSort(urlSort);
    setVisibleCount(PAGE_SIZE);
  }, [searchParams]);

  const allSizes = useMemo(
    () => Array.from(new Set(products.flatMap((p) => p.sizes || []))),
    [products]
  );

  const allColors = useMemo(
    () =>
      Array.from(
        new Set(products.flatMap((p) => (p.colors || []).map((c) => c.name)))
      ),
    [products]
  );

  const filteredProducts = useMemo(() => {
    return products
      .filter((p) => {
        if (filters.category && p.categorySlug !== filters.category) return false;
        if (
          filters.brands.length &&
          !filters.brands.includes(p.brandSlug)
        )
          return false;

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
  }, [products, filters, sort]);

  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setVisibleCount(PAGE_SIZE);
    if (key === 'category') {
      const nextParams = new URLSearchParams(searchParams);
      if (value) nextParams.set('category', value);
      else nextParams.delete('category');
      setSearchParams(nextParams, { replace: true });
    }
  };

  const resetAll = () => {
    setFilters({
      category: '',
      brands: [],
      minPrice: '',
      maxPrice: '',
      sizes: [],
      colors: [],
    });
    setSort('popularity');
    setVisibleCount(PAGE_SIZE);
    setSearchParams({}, { replace: true });
  };

  const visibleProducts = filteredProducts.slice(0, visibleCount);
  const activeCategoryName = categories.find(
    (c) => c.slug === filters.category
  )?.name;

  return (
    <div>
      <section className="page-hero">
        <div className="container">
          <Breadcrumb
            items={[
              { label: 'Shop', to: '/shop' },
              ...(activeCategoryName ? [{ label: activeCategoryName }] : []),
            ]}
          />
          <span className="eyebrow">The Complete Archive</span>
          <h1 className="page-hero__title">
            {activeCategoryName || 'All Luxury Pieces'}
          </h1>
          <p className="page-hero__copy">
            Filter across streetwear, footwear, Swiss horology, outerwear, and
            tailored separates from eight international fashion houses.
          </p>
        </div>
      </section>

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
                sizes={allSizes}
                colors={allColors}
                filters={filters}
                onFilterChange={handleFilterChange}
                onReset={resetAll}
              />
            </div>

            <div>
              <div className="shop-toolbar">
                <span className="shop-toolbar__count">
                  Showing {visibleProducts.length} of {filteredProducts.length}{' '}
                  Pieces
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

              {visibleProducts.length > 0 ? (
                <>
                  <ProductGrid products={visibleProducts} columns={3} />

                  {visibleCount < filteredProducts.length && (
                    <div className="pagination-bar">
                      <button
                        type="button"
                        className="btn btn--secondary"
                        onClick={() => setVisibleCount((prev) => prev + PAGE_SIZE)}
                      >
                        Load More Pieces (
                        {filteredProducts.length - visibleCount} Remaining)
                      </button>
                    </div>
                  )}
                </>
              ) : (
                <EmptyState
                  title="No Archive Matches"
                  description="No items match your current filter combination. Clear filters to view the entire vault."
                  actionLabel="Reset All Filters"
                  onAction={resetAll}
                />
              )}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
