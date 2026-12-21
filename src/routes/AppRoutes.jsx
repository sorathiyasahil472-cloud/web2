import { Route, Routes } from 'react-router-dom';
import MainLayout from '../layouts/MainLayout';
import AccountLayout from '../layouts/AccountLayout';
import HomePage from '../pages/HomePage';
import BrandsPage from '../pages/BrandsPage';
import BrandDetailsPage from '../pages/BrandDetailsPage';
import ShopPage from '../pages/ShopPage';
import ProductDetailsPage from '../pages/ProductDetailsPage';
import CartPage from '../pages/CartPage';
import CheckoutPage from '../pages/CheckoutPage';
import SearchPage from '../pages/SearchPage';
import WishlistPage from '../pages/WishlistPage';
import LoginPage from '../pages/LoginPage';
import RegisterPage from '../pages/RegisterPage';
import ForgotPasswordPage from '../pages/ForgotPasswordPage';
import AccountProfilePage from '../pages/AccountProfilePage';
import AccountOrdersPage from '../pages/AccountOrdersPage';
import AccountOrderDetailsPage from '../pages/AccountOrderDetailsPage';
import AccountAddressesPage from '../pages/AccountAddressesPage';
import EmptyState from '../components/EmptyState';

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/brands" element={<BrandsPage />} />
        <Route path="/brands/:slug" element={<BrandDetailsPage />} />
        <Route path="/shop" element={<ShopPage />} />
        <Route path="/product/:id" element={<ProductDetailsPage />} />
        <Route path="/cart" element={<CartPage />} />
        <Route path="/checkout" element={<CheckoutPage />} />
        <Route path="/search" element={<SearchPage />} />
        <Route path="/wishlist" element={<WishlistPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />

        <Route path="/account" element={<AccountLayout />}>
          <Route index element={<AccountProfilePage />} />
          <Route path="orders" element={<AccountOrdersPage />} />
          <Route path="orders/:orderId" element={<AccountOrderDetailsPage />} />
          <Route path="wishlist" element={<WishlistPage embedded />} />
          <Route path="addresses" element={<AccountAddressesPage />} />
        </Route>

        <Route
          path="*"
          element={
            <section className="section">
              <div className="container">
                <EmptyState
                  title="Archive Page Not Found"
                  description="The requested route does not exist in THE DRIP VAULT."
                  actionLabel="Return Home"
                  actionTo="/"
                />
              </div>
            </section>
          }
        />
      </Route>
    </Routes>
  );
}
