import { NavLink, Navigate, Outlet, useLocation } from 'react-router-dom';
import { LogOut, MapPin, Package, Heart, User } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import { useAuth } from '../hooks/useAuth';

export default function AccountLayout() {
  const { isAuthenticated, user, logout } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  const navItems = [
    { label: 'Profile', to: '/account', icon: User, end: true },
    { label: 'My Orders', to: '/account/orders', icon: Package },
    { label: 'Wishlist', to: '/account/wishlist', icon: Heart },
    { label: 'Saved Addresses', to: '/account/addresses', icon: MapPin },
  ];

  return (
    <section className="section">
      <div className="container">
        <Breadcrumb items={[{ label: 'Account' }]} />

        <div className="section-header">
          <div>
            <span className="eyebrow">{user?.tier || 'Vault Client'}</span>
            <h1 className="section-header__title">
              Welcome, {user?.name || 'Member'}
            </h1>
          </div>
          <button
            type="button"
            className="btn btn--ghost btn--sm"
            onClick={logout}
          >
            <LogOut size={14} />
            <span>Sign Out</span>
          </button>
        </div>

        <div className="account-layout">
          <nav className="account-nav" aria-label="Account sections">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    `account-nav__link ${
                      isActive ? 'account-nav__link--active' : ''
                    }`
                  }
                >
                  <span>{item.label}</span>
                  <Icon size={15} />
                </NavLink>
              );
            })}
          </nav>

          <div>
            <Outlet />
          </div>
        </div>
      </div>
    </section>
  );
}
