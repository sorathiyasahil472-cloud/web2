import { Link } from 'react-router-dom';
import BrandCard from '../components/BrandCard';
import Breadcrumb from '../components/Breadcrumb';
import LoadingSpinner from '../components/LoadingSpinner';
import { useCatalog } from '../hooks/useCatalog';

export default function BrandsPage() {
  const { brands, products, loading } = useCatalog();

  const countForBrand = (slug) =>
    products.filter((p) => p.brandSlug === slug).length;

  return (
    <div>
      <section className="page-hero">
        <div className="container">
          <Breadcrumb items={[{ label: 'Brands' }]} />
          <span className="eyebrow">International Houses</span>
          <h1 className="page-hero__title">Brand Directory</h1>
          <p className="page-hero__copy">
            Explore our complete roster of luxury ateliers, heritage sport
            houses, and Swiss horology icons—each curated for authenticity and
            craftsmanship.
          </p>

          {/* Brand Quick Navigation */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: '0.5rem',
              marginTop: '1.5rem',
            }}
          >
            {brands.map((brand) => (
              <Link
                key={brand.id}
                to={`/brands/${brand.slug}`}
                className="btn btn--ghost btn--sm"
              >
                {brand.name}
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          {loading ? (
            <LoadingSpinner />
          ) : (
            <div className="brands-grid">
              {brands.map((brand) => (
                <BrandCard
                  key={brand.id}
                  brand={brand}
                  productCount={countForBrand(brand.slug)}
                />
              ))}
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
