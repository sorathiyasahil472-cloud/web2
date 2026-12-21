import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import BrandCard from '../components/BrandCard';
import CategoryCard from '../components/CategoryCard';
import ProductGrid from '../components/ProductGrid';
import Newsletter from '../components/Newsletter';
import LoadingSpinner from '../components/LoadingSpinner';
import { useCatalog } from '../hooks/useCatalog';
import { FEATURED_COLLECTIONS } from '../data/categories';
import { handleImageError } from '../utils/imageFallback';

export default function HomePage() {
  const { products, brands, categories, loading } = useCatalog();

  const trendingProducts = products.filter((p) => p.isTrending).slice(0, 4);
  const newArrivals = products.filter((p) => p.isNewArrival).slice(0, 4);
  const bestSellers = products.filter((p) => p.isBestSeller).slice(0, 4);

  const countByBrand = (slug) =>
    products.filter((p) => p.brandSlug === slug).length;
  const countByCategory = (slug) =>
    products.filter((p) => p.categorySlug === slug).length;

  return (
    <div>
      {/* Hero Banner */}
      <section className="hero" aria-label="Featured seasonal editorial">
        <div className="hero__content">
          <span className="eyebrow">Autumn / Winter Archive 2026</span>
          <h1 className="hero__title">Curated Luxury. Engineered Street.</h1>
          <p className="hero__copy">
            Discover authenticated silhouettes from Amiri, Chrome Hearts, Rolex,
            Nike, Puma, Woodland, US Polo Assn., and Shoppers Stop—united under
            one editorial vault.
          </p>
          <div className="hero__actions">
            <Link to="/shop" className="btn btn--inverse">
              <span>Explore The Vault</span>
              <ArrowRight size={15} />
            </Link>
            <Link to="/brands" className="btn btn--ghost" style={{ color: '#fff', borderColor: '#525252' }}>
              <span>View All Brands</span>
            </Link>
          </div>
        </div>

        <div className="hero__media">
          <img
            src="https://images.unsplash.com/photo-1509631179647-0177331693ae?auto=format&fit=crop&w=1400&q=80"
            alt="THE DRIP VAULT luxury streetwear editorial"
            className="hero__img"
            onError={(e) => handleImageError(e, 'THE DRIP VAULT', 'AUTUMN / WINTER 2026')}
          />
          <div className="hero__caption">
            8 International Houses &bull; Authenticated Provenance
          </div>
        </div>
      </section>

      {/* Brand Strip */}
      <div className="brand-marquee" aria-label="Featured houses directory">
        <div className="container brand-marquee__row">
          {brands.map((brand) => (
            <Link
              key={brand.id}
              to={`/brands/${brand.slug}`}
              className="brand-marquee__item"
            >
              {brand.name}
            </Link>
          ))}
        </div>
      </div>

      {/* Featured Brands Grid */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <div>
              <span className="eyebrow">The Roster</span>
              <h2 className="section-header__title">Featured Houses</h2>
            </div>
            <Link to="/brands" className="section-header__link">
              <span>All Brands</span>
              <ArrowRight size={14} />
            </Link>
          </div>

          {loading ? (
            <LoadingSpinner />
          ) : (
            <div className="brands-grid">
              {brands.slice(0, 4).map((brand) => (
                <BrandCard
                  key={brand.id}
                  brand={brand}
                  productCount={countByBrand(brand.slug)}
                />
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Trending Products */}
      <section className="section section--tinted">
        <div className="container">
          <div className="section-header">
            <div>
              <span className="eyebrow">High Demand</span>
              <h2 className="section-header__title">Trending Now</h2>
            </div>
            <Link to="/shop?sort=popularity" className="section-header__link">
              <span>Shop Trending</span>
              <ArrowRight size={14} />
            </Link>
          </div>

          <ProductGrid products={trendingProducts} />
        </div>
      </section>

      {/* Featured Collections */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <div>
              <span className="eyebrow">Editorial Edits</span>
              <h2 className="section-header__title">Featured Collections</h2>
            </div>
            <Link to="/shop" className="section-header__link">
              <span>Browse Catalog</span>
              <ArrowRight size={14} />
            </Link>
          </div>

          <div className="collections-grid">
            {FEATURED_COLLECTIONS.map((col) => {
              const matchedCat = categories.find(
                (c) => c.slug === col.categorySlug
              );
              return (
                <CategoryCard
                  key={col.id}
                  category={{
                    slug: col.categorySlug,
                    name: col.title,
                    image: col.image,
                  }}
                  count={matchedCat ? countByCategory(matchedCat.slug) : undefined}
                />
              );
            })}
          </div>
        </div>
      </section>

      {/* Promotional Split */}
      <section className="section section--tight">
        <div className="container promo-split">
          <article className="promo-tile">
            <img
              src="https://images.unsplash.com/photo-1547996160-81dfa63595aa?auto=format&fit=crop&w=1200&q=80"
              alt="Rolex certified luxury watches"
              className="promo-tile__img"
              onError={(e) => handleImageError(e, 'ROLEX VAULT', 'SWISS CHRONOMETERS')}
            />
            <div className="promo-tile__content">
              <span className="eyebrow" style={{ color: '#d4d4d4' }}>
                Horology Division
              </span>
              <h3 className="promo-tile__title">The Geneva Watch Vault</h3>
              <p className="promo-tile__copy">
                Collector-grade Oystersteel Submariner and Datejust references
                with full mechanical certification.
              </p>
              <Link to="/brands/rolex" className="btn btn--inverse btn--sm">
                Discover Rolex
              </Link>
            </div>
          </article>

          <article className="promo-tile">
            <img
              src="https://images.unsplash.com/photo-1556906781-9a412961c28c?auto=format&fit=crop&w=1200&q=80"
              alt="Archival footwear rotation"
              className="promo-tile__img"
              onError={(e) => handleImageError(e, 'FOOTWEAR ARCHIVE', 'NIKE • PUMA • WOODLAND')}
            />
            <div className="promo-tile__content">
              <span className="eyebrow" style={{ color: '#d4d4d4' }}>
                Footwear Rotation
              </span>
              <h3 className="promo-tile__title">Court, Terrace &amp; Terrain</h3>
              <p className="promo-tile__copy">
                Archival Nike runners, Puma Palermo suedes, and full-grain
                Woodland nubuck boots built for any city.
              </p>
              <Link to="/shop?category=footwear" className="btn btn--inverse btn--sm">
                Shop Footwear
              </Link>
            </div>
          </article>
        </div>
      </section>

      {/* New Arrivals */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <div>
              <span className="eyebrow">Just Landed</span>
              <h2 className="section-header__title">New Arrivals</h2>
            </div>
            <Link to="/shop?sort=newest" className="section-header__link">
              <span>View New In</span>
              <ArrowRight size={14} />
            </Link>
          </div>

          <ProductGrid products={newArrivals} />
        </div>
      </section>

      {/* Best Sellers */}
      <section className="section section--tinted">
        <div className="container">
          <div className="section-header">
            <div>
              <span className="eyebrow">Client Favorites</span>
              <h2 className="section-header__title">Best Sellers</h2>
            </div>
            <Link to="/shop" className="section-header__link">
              <span>Shop All Pieces</span>
              <ArrowRight size={14} />
            </Link>
          </div>

          <ProductGrid products={bestSellers} />
        </div>
      </section>

      {/* Newsletter */}
      <Newsletter />
    </div>
  );
}
