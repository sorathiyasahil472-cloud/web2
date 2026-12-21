import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { readStorage, writeStorage } from '../utils/storage';
import { USE_MOCK_DATA } from '../services/apiClient';
import { wishlistService } from '../services/wishlistService';
import { AuthContext } from './AuthContext';

export const WishlistContext = createContext(null);

const WISHLIST_STORAGE_KEY = 'tdv_wishlist_items';

export function WishlistProvider({ children }) {
  const auth = useContext(AuthContext);
  const isAuthenticated = Boolean(auth?.isAuthenticated);
  const [wishlistIds, setWishlistIds] = useState(() =>
    readStorage(WISHLIST_STORAGE_KEY, [])
  );

  useEffect(() => {
    if (USE_MOCK_DATA || !isAuthenticated) {
      writeStorage(WISHLIST_STORAGE_KEY, wishlistIds);
    }
  }, [wishlistIds, isAuthenticated]);

  useEffect(() => {
    let active = true;
    async function syncWishlist() {
      if (USE_MOCK_DATA || !isAuthenticated) return;
      try {
        const guestIds = readStorage(WISHLIST_STORAGE_KEY, []);
        if (guestIds.length > 0) {
          for (const pid of guestIds) {
            try {
              await wishlistService.addItem(pid);
            } catch {
              // Ignore invalid product IDs during guest merge
            }
          }
          writeStorage(WISHLIST_STORAGE_KEY, []);
        }
        const serverWishlist = await wishlistService.getWishlist();
        if (active && serverWishlist?.productIds) {
          setWishlistIds(serverWishlist.productIds);
        }
      } catch {
        // Keep local wishlist if backend sync fails transiently
      }
    }
    syncWishlist();
    return () => {
      active = false;
    };
  }, [isAuthenticated]);

  const isInWishlist = useCallback(
    (productId) => wishlistIds.includes(productId),
    [wishlistIds]
  );

  const toggleWishlist = useCallback(
    async (productId) => {
      if (!productId) return;
      const alreadySaved = wishlistIds.includes(productId);
      if (!USE_MOCK_DATA && isAuthenticated) {
        try {
          const updated = alreadySaved
            ? await wishlistService.removeItem(productId)
            : await wishlistService.addItem(productId);
          if (updated?.productIds) {
            setWishlistIds(updated.productIds);
            return;
          }
        } catch {
          // Fall through to optimistic state update if needed
        }
      }
      setWishlistIds((prev) =>
        prev.includes(productId)
          ? prev.filter((id) => id !== productId)
          : [...prev, productId]
      );
    },
    [wishlistIds, isAuthenticated]
  );

  const removeFromWishlist = useCallback(
    async (productId) => {
      if (!USE_MOCK_DATA && isAuthenticated) {
        try {
          const updated = await wishlistService.removeItem(productId);
          if (updated?.productIds) {
            setWishlistIds(updated.productIds);
            return;
          }
        } catch {
          // Ignore error and update local state
        }
      }
      setWishlistIds((prev) => prev.filter((id) => id !== productId));
    },
    [isAuthenticated]
  );

  const value = useMemo(
    () => ({
      wishlistIds,
      wishlistCount: wishlistIds.length,
      isInWishlist,
      toggleWishlist,
      removeFromWishlist,
    }),
    [wishlistIds, isInWishlist, toggleWishlist, removeFromWishlist]
  );

  return (
    <WishlistContext.Provider value={value}>{children}</WishlistContext.Provider>
  );
}
