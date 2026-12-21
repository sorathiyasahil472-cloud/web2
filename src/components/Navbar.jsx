import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import {
  Heart,
  Menu,
  Search,
  ShoppingBag,
  User,
  X,
  ArrowRight,
} from 'lucide-react';
import SearchBar from './SearchBar';
import { NAV_LINKS } from '../data/navigation';
import { useCart } from '../hooks/useCart';
import { useWishlist } from '../hooks/useWishlist';
import { useAuth } from '../hooks/useAuth';
import { useCatalog } from '../hooks/useCatalog';

export default function Navbar() {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [mobileSearchOpen, setMobileSearchOpen] = useState(false);
  const { totalCount } = useCart();
  const { wishlistCount } = useWishlist();
  const { isAuthenticated } = useAuth();
  const { brands } = useCatalog();

  return (
    <>
      <header className="navbar">
        <div className="container navbar__inner">
          {/* Left Navigation */}
          <div className="navbar__left">
            <button
              type="button"
              className="navbar__menu-btn"
              onClick={() => setDrawerOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={20} />
            </button>

            <nav className="navbar__links" aria-label="Primary navigation">
              {NAV_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `navbar__link ${isActive ? 'navbar__link--active' : ''}`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </div>

          {/* Center Logo */}
          <Link to="/" className="navbar__logo" aria-label="THE DRIP VAULT Home">
            <span className="navbar__logo-main">THE DRIP VAULT</span>
            <span className="navbar__logo-sub">Luxury Multi-Brand House</span>
          </Link>

          {/* Right Actions */}
          <div className="navbar__actions">
            <div className="navbar__search-inline">
              <SearchBar placeholder="Search vault..." />
            </div>

            <button
              type="button"
              className="navbar__icon-btn navbar__menu-btn"
              onClick={() => setMobileSearchOpen((prev) => !prev)}
              aria-label="Toggle search"
            >
              <Search size={18} />
            </button>

            <Link
              to={isAuthenticated ? '/account' : '/login'}
              className="navbar__icon-btn"
              aria-label={isAuthenticated ? 'My account' : 'Sign in'}
              title={isAuthenticated ? 'My Account' : 'Sign In'}
            >
              <User size={19} strokeWidth={1.75} />
            </Link>

            <Link
              to="/wishlist"
              className="navbar__icon-btn"
              aria-label={`Wishlist (${wishlistCount} items)`}
              title="Wishlist"
            >
              <Heart size={19} strokeWidth={1.75} />
              {wishlistCount > 0 && (
                <span className="navbar__badge">{wishlistCount}</span>
              )}
            </Link>

            <Link
              to="/cart"
              className="navbar__icon-btn"
              aria-label={`Shopping bag (${totalCount} items)`}
              title="Shopping Bag"
            >
              <ShoppingBag size={19} strokeWidth={1.75} />
              {totalCount > 0 && (
                <span className="navbar__badge">{totalCount}</span>
              )}
            </Link>
          </div>
        </div>

        {mobileSearchOpen && (
          <div className="navbar__mobile-search">
            <SearchBar
              variant="boxed"
              placeholder="Search brands, footwear, watches..."
              onSearchSubmit={() => setMobileSearchOpen(false)}
            />
          </div>
        )}
      </header>

      {/* Mobile Navigation Drawer */}
      {drawerOpen && (
        <>
          <div
            className="drawer-backdrop"
            onClick={() => setDrawerOpen(false)}
            aria-hidden="true"
          />
          <aside
            className="mobile-drawer"
            role="dialog"
            aria-modal="true"
            aria-label="Mobile navigation"
          >
            <div className="mobile-drawer__header">
              <span className="navbar__logo-main" style={{ fontSize: '1.1rem' }}>
                THE DRIP VAULT
              </span>
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                aria-label="Close menu"
              >
                <X size={20} />
              </button>
            </div>

            <div className="mobile-drawer__body">
              <SearchBar
                variant="boxed"
                onSearchSubmit={() => setDrawerOpen(false)}
              />

              <nav className="mobile-drawer__nav" aria-label="Mobile links">
                {NAV_LINKS.map((item) => (
                  <Link
                    key={item.to}
                    to={item.to}
                    className="mobile-drawer__link"
                    onClick={() => setDrawerOpen(false)}
                  >
                    <span>{item.label}</span>
                    <ArrowRight size={14} />
                  </Link>
                ))}
                <Link
                  to="/wishlist"
                  className="mobile-drawer__link"
                  onClick={() => setDrawerOpen(false)}
                >
                  <span>Wishlist ({wishlistCount})</span>
                  <ArrowRight size={14} />
                </Link>
                <Link
                  to={isAuthenticated ? '/account' : '/login'}
                  className="mobile-drawer__link"
                  onClick={() => setDrawerOpen(false)}
                >
                  <span>{isAuthenticated ? 'My Account' : 'Sign In / Join'}</span>
                  <ArrowRight size={14} />
                </Link>
              </nav>

              <div>
                <p className="mobile-drawer__brands-title">Curated Houses</p>
                <div className="mobile-drawer__brand-grid">
                  {brands.map((brand) => (
                    <Link
                      key={brand.id}
                      to={`/brands/${brand.slug}`}
                      className="mobile-drawer__brand-chip"
                      onClick={() => setDrawerOpen(false)}
                    >
                      {brand.name}
                    </Link>
                  ))}
                </div>
              </div>
            </div>
          </aside>
        </>
      )}
    </>
  );
}
