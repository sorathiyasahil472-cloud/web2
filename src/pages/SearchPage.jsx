import { useMemo } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Search as SearchIcon } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import SearchBar from '../components/SearchBar';
import ProductGrid from '../components/ProductGrid';
import BrandCard from '../components/BrandCard';
import EmptyState from '../components/EmptyState';
import { useCatalog } from '../hooks/useCatalog';

const POPULAR_TERMS = [
  'Amiri',
  'Rolex',
  'Chrome Hearts',
  'Nike Air Max',
  'Blazer',
  'Nubuck Boot',
];

export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = (searchParams.get('q') || '').trim();
  const { products, brands } = useCatalog();

  const matchingBrands = useMemo(() => {
    if (!query) return [];
    const q = query.toLowerCase();
    return brands.filter(
      (b) =>
        b.name.toLowerCase().includes(q) ||
        b.tagline.toLowerCase().includes(q) ||
        b.origin.toLowerCase().includes(q)
    );
  }, [brands, query]);

  const matchingProducts = useMemo(() => {
    if (!query) return [];
    const q = query.toLowerCase();
    return products.filter(
      (p) =>
        p.name.toLowerCase().includes(q) ||
        p.brand.toLowerCase().includes(q) ||
        p.category.toLowerCase().includes(q) ||
        p.description.toLowerCase().includes(q)
    );
  }, [products, query]);

  const handleSearchSubmit = (nextQuery) => {
    if (nextQuery) {
      setSearchParams({ q: nextQuery });
    } else {
      setSearchParams({});
    }
  };

  return (
    <div>
      <section className="page-hero">
        <div className="container">
          <Breadcrumb items={[{ label: 'Search' }]} />
          <span className="eyebrow">Vault Archive Search</span>
          <h1 className="page-hero__title">
            {query ? `Results for “${query}”` : 'Search THE DRIP VAULT'}
          </h1>

          <div style={{ maxWidth: '640px', marginTop: '1.25rem' }}>
            <SearchBar
              variant="boxed"
              initialValue={query}
              placeholder="Search by brand, category, or product name..."
              onSearchSubmit={handleSearchSubmit}
            />
          </div>

          <div style={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem', marginTop: '1rem' }}>
            <span className="eyebrow" style={{ marginRight: '0.35rem' }}>
              Suggested:
            </span>
            {POPULAR_TERMS.map((term) => (
              <button
                key={term}
                type="button"
                className="filter-chip"
                onClick={() => handleSearchSubmit(term)}
              >
                {term}
              </button>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          {!query ? (
            <EmptyState
              icon={SearchIcon}
              title="Begin Exploring the Archive"
              description="Enter a brand house, product silhouette, or category above—or choose a suggested search term."
              actionLabel="Browse All Pieces"
              actionTo="/shop"
            />
          ) : matchingBrands.length === 0 && matchingProducts.length === 0 ? (
            <EmptyState
              icon={SearchIcon}
              title={`No Results Found for “${query}”`}
              description="Try searching for Amiri, Chrome Hearts, Rolex, Nike, Puma, Woodland, US Polo Assn., or Shoppers Stop."
              actionLabel="Clear Search"
              onAction={() => handleSearchSubmit('')}
            />
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '3.5rem' }}>
              {matchingBrands.length > 0 && (
                <div>
                  <div className="section-header">
                    <div>
                      <span className="eyebrow">Matching Houses</span>
                      <h2 className="section-header__title">
                        Brands ({matchingBrands.length})
                      </h2>
                    </div>
                    <Link to="/brands" className="section-header__link">
                      All Brands
                    </Link>
                  </div>
                  <div className="brands-grid">
                    {matchingBrands.map((brand) => (
                      <BrandCard key={brand.id} brand={brand} />
                    ))}
                  </div>
                </div>
              )}

              {matchingProducts.length > 0 && (
                <div>
                  <div className="section-header">
                    <div>
                      <span className="eyebrow">Matching Pieces</span>
                      <h2 className="section-header__title">
                        Products ({matchingProducts.length})
                      </h2>
                    </div>
                    <Link to="/shop" className="section-header__link">
                      View Full Shop
                    </Link>
                  </div>
                  <ProductGrid products={matchingProducts} />
                </div>
              )}
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
