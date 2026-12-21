import { Heart } from 'lucide-react';
import { useWishlist } from '../hooks/useWishlist';
import { useCart } from '../hooks/useCart';

export default function WishlistButton({
  productId,
  productName,
  variant = 'icon',
}) {
  const { isInWishlist, toggleWishlist } = useWishlist();
  const { showToast } = useCart();
  const active = isInWishlist(productId);

  const handleClick = (e) => {
    e.preventDefault();
    e.stopPropagation();
    toggleWishlist(productId);
    if (showToast) {
      showToast(
        active
          ? `${productName || 'Item'} removed from wishlist`
          : `${productName || 'Item'} saved to wishlist`
      );
    }
  };

  return (
    <button
      type="button"
      className={`wishlist-btn ${active ? 'wishlist-btn--active' : ''} ${
        variant === 'labeled' ? 'wishlist-btn--labeled' : ''
      }`}
      onClick={handleClick}
      aria-label={active ? 'Remove from wishlist' : 'Add to wishlist'}
      aria-pressed={active}
    >
      <Heart
        size={16}
        fill={active ? 'currentColor' : 'none'}
        strokeWidth={1.75}
      />
      {variant === 'labeled' && (
        <span>{active ? 'Saved' : 'Wishlist'}</span>
      )}
    </button>
  );
}
