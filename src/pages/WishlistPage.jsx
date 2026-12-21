import { Heart } from 'lucide-react';
import Breadcrumb from '../components/Breadcrumb';
import ProductGrid from '../components/ProductGrid';
import EmptyState from '../components/EmptyState';
import { useWishlist } from '../hooks/useWishlist';
import { useCatalog } from '../hooks/useCatalog';

export default function WishlistPage({ embedded = false }) {
  const { wishlistIds } = useWishlist();
  const { products } = useCatalog();

  const savedProducts = products.filter((p) => wishlistIds.includes(p.id));

  const content =
    savedProducts.length === 0 ? (
      <EmptyState
        icon={Heart}
        title="Your Wishlist is Empty"
        description="Save coveted streetwear, footwear, and timepieces to revisit them anytime."
        actionLabel="Explore The Vault"
        actionTo="/shop"
      />
    ) : (
      <ProductGrid products={savedProducts} columns={embedded ? 3 : 4} />
    );

  if (embedded) {
    return (
      <div className="account-card">
        <div className="section-header" style={{ marginBottom: '1.5rem' }}>
          <div>
            <span className="eyebrow">Curated Archive</span>
            <h2 className="section-header__title">
              Saved Wishlist ({savedProducts.length})
            </h2>
          </div>
        </div>
        {content}
      </div>
    );
  }

  return (
    <section className="section">
      <div className="container">
        <Breadcrumb items={[{ label: 'Wishlist' }]} />
        <div className="section-header">
          <div>
            <span className="eyebrow">Saved Archive</span>
            <h1 className="section-header__title">
              My Wishlist ({savedProducts.length})
            </h1>
          </div>
        </div>
        {content}
      </div>
    </section>
  );
}
