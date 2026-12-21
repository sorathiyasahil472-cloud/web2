import { useEffect } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { Check } from 'lucide-react';
import AnnouncementBar from '../components/AnnouncementBar';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import { useCart } from '../hooks/useCart';

export default function MainLayout() {
  const { pathname } = useLocation();
  const { toastMessage } = useCart();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <div className="app-shell">
      <AnnouncementBar />
      <Navbar />
      <main className="app-main">
        <Outlet />
      </main>
      <Footer />

      {toastMessage && (
        <div className="vault-toast" role="status" aria-live="polite">
          <Check size={15} />
          <span>{toastMessage}</span>
        </div>
      )}
    </div>
  );
}
