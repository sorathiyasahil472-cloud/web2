import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { readStorage, writeStorage } from '../utils/storage';
import { getDiscountedPrice } from '../utils/formatters';
import { USE_MOCK_DATA, extractApiError } from '../services/apiClient';
import { cartService } from '../services/cartService';
import { AuthContext } from './AuthContext';

export const CartContext = createContext(null);

const CART_STORAGE_KEY = 'tdv_cart_items';

export function CartProvider({ children }) {
  const auth = useContext(AuthContext);
  const isAuthenticated = Boolean(auth?.isAuthenticated);
  const [items, setItems] = useState(() => readStorage(CART_STORAGE_KEY, []));
  const [serverSummary, setServerSummary] = useState(null);
  const [toastMessage, setToastMessage] = useState('');

  useEffect(() => {
    if (USE_MOCK_DATA || !isAuthenticated) {
      writeStorage(CART_STORAGE_KEY, items);
    }
  }, [items, isAuthenticated]);

  const showToast = useCallback((message) => {
    setToastMessage(message);
  }, []);

  useEffect(() => {
    if (!toastMessage) return undefined;
    const timer = setTimeout(() => setToastMessage(''), 2800);
    return () => clearTimeout(timer);
  }, [toastMessage]);

  const applyServerCart = useCallback((cartData) => {
    if (!cartData) return;
    setItems(cartData.items || []);
    setServerSummary({
      subtotal: cartData.subtotal,
      discountedSubtotal: cartData.discountedSubtotal,
      discountSavings: cartData.discountSavings,
      shipping: cartData.shipping,
      estimatedTotal: cartData.estimatedTotal,
      totalCount: cartData.totalCount,
    });
  }, []);

  useEffect(() => {
    let active = true;
    async function syncCartWithBackend() {
      if (USE_MOCK_DATA || !isAuthenticated) {
        setServerSummary(null);
        return;
      }
      try {
        // Merge any guest items stored locally before loading persistent DB cart
        const guestItems = readStorage(CART_STORAGE_KEY, []);
        if (guestItems.length > 0) {
          for (const g of guestItems) {
            try {
              await cartService.addItem({
                productId: g.productId,
                size: g.size,
                color: g.color,
                quantity: g.quantity,
              });
            } catch {
              // Ignore invalid/out-of-stock guest item during merge
            }
          }
          writeStorage(CART_STORAGE_KEY, []);
        }
        const serverCart = await cartService.getCart();
        if (active && serverCart) {
          applyServerCart(serverCart);
        }
      } catch {
        // Keep local cart if backend fetch fails transiently
      }
    }
    syncCartWithBackend();
    return () => {
      active = false;
    };
  }, [isAuthenticated, applyServerCart]);

  const addToCart = useCallback(
    async (product, options = {}) => {
      if (!product) return;
      const selectedSize = options.size || product.sizes?.[0] || 'One Size';
      const selectedColor =
        options.color || product.colors?.[0]?.name || 'Default';
      const quantity = Math.max(1, Number(options.quantity) || 1);

      if (!USE_MOCK_DATA && isAuthenticated) {
        try {
          const updated = await cartService.addItem({
            productId: product.id,
            variantId: options.variantId,
            size: selectedSize,
            color: selectedColor,
            quantity,
          });
          applyServerCart(updated);
          showToast(`${product.name} added to bag`);
        } catch (err) {
          showToast(extractApiError(err, 'Could not add item to bag'));
        }
        return;
      }

      const lineKey = `${product.id}__${selectedSize}__${selectedColor}`;
      setItems((prev) => {
        const existingIndex = prev.findIndex((item) => item.lineKey === lineKey);
        if (existingIndex > -1) {
          const updated = [...prev];
          updated[existingIndex] = {
            ...updated[existingIndex],
            quantity: updated[existingIndex].quantity + quantity,
          };
          return updated;
        }
        return [
          ...prev,
          {
            lineKey,
            productId: product.id,
            name: product.name,
            brand: product.brand,
            brandSlug: product.brandSlug,
            image: product.images?.[0] || '',
            price: product.price,
            discount: product.discount || 0,
            size: selectedSize,
            color: selectedColor,
            quantity,
          },
        ];
      });

      showToast(`${product.name} added to bag`);
    },
    [isAuthenticated, applyServerCart, showToast]
  );

  const updateQuantity = useCallback(
    async (lineKey, nextQty) => {
      const qty = Math.max(1, Number(nextQty) || 1);
      if (!USE_MOCK_DATA && isAuthenticated) {
        const target = items.find(
          (i) => i.lineKey === lineKey || i.id === lineKey
        );
        if (target?.id) {
          try {
            const updated = await cartService.updateItem(target.id, qty);
            applyServerCart(updated);
          } catch (err) {
            showToast(extractApiError(err, 'Unable to update quantity'));
          }
        }
        return;
      }
      setItems((prev) =>
        prev.map((item) =>
          item.lineKey === lineKey ? { ...item, quantity: qty } : item
        )
      );
    },
    [isAuthenticated, items, applyServerCart, showToast]
  );

  const removeFromCart = useCallback(
    async (lineKey) => {
      if (!USE_MOCK_DATA && isAuthenticated) {
        const target = items.find(
          (i) => i.lineKey === lineKey || i.id === lineKey
        );
        if (target?.id) {
          try {
            const updated = await cartService.removeItem(target.id);
            applyServerCart(updated);
          } catch (err) {
            showToast(extractApiError(err, 'Unable to remove item'));
          }
        }
        return;
      }
      setItems((prev) => prev.filter((item) => item.lineKey !== lineKey));
    },
    [isAuthenticated, items, applyServerCart, showToast]
  );

  const clearCart = useCallback(async () => {
    if (!USE_MOCK_DATA && isAuthenticated) {
      try {
        const cleared = await cartService.clearCart();
        applyServerCart(cleared);
      } catch {
        setItems([]);
      }
      return;
    }
    setItems([]);
  }, [isAuthenticated, applyServerCart]);

  const summary = useMemo(() => {
    if (serverSummary) return serverSummary;

    const subtotal = items.reduce(
      (sum, item) => sum + item.price * item.quantity,
      0
    );
    const discountedSubtotal = items.reduce(
      (sum, item) =>
        sum + getDiscountedPrice(item.price, item.discount) * item.quantity,
      0
    );
    const discountSavings = Math.max(0, subtotal - discountedSubtotal);
    const shipping =
      discountedSubtotal === 0 || discountedSubtotal >= 300 ? 0 : 25;
    const estimatedTotal = discountedSubtotal + shipping;
    const totalCount = items.reduce((sum, item) => sum + item.quantity, 0);

    return {
      subtotal,
      discountedSubtotal,
      discountSavings,
      shipping,
      estimatedTotal,
      totalCount,
    };
  }, [items, serverSummary]);

  const value = useMemo(
    () => ({
      items,
      ...summary,
      toastMessage,
      showToast,
      addToCart,
      updateQuantity,
      removeFromCart,
      clearCart,
    }),
    [
      items,
      summary,
      toastMessage,
      showToast,
      addToCart,
      updateQuantity,
      removeFromCart,
      clearCart,
    ]
  );

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}
