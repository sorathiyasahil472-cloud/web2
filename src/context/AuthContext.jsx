import { createContext, useCallback, useEffect, useMemo, useState } from 'react';
import { readStorage, writeStorage } from '../utils/storage';
import { USE_MOCK_DATA } from '../services/apiClient';
import { authService } from '../services/authService';
import { orderService } from '../services/orderService';

export const AuthContext = createContext(null);

const USER_KEY = 'tdv_auth_user';
const ORDERS_KEY = 'tdv_user_orders';
const ADDRESSES_KEY = 'tdv_user_addresses';

const SEED_ORDERS = [
  {
    id: 'TDV-842190',
    createdAt: '2026-11-28T14:20:00.000Z',
    status: 'Delivered',
    paymentMethod: 'Card',
    subtotal: 1380,
    discountSavings: 0,
    shipping: 0,
    total: 1380,
    shippingAddress: {
      fullName: 'Aarav Mehta',
      line1: '420 Mercer Street, Apt 8B',
      city: 'New York',
      state: 'NY',
      postalCode: '10013',
      country: 'United States',
      phone: '+1 (212) 555-0194',
    },
    items: [
      {
        productId: 'TDV-CH-003',
        name: 'Chrome Hearts Cemetery Cross Heavyweight Hoodie',
        brand: 'Chrome Hearts',
        size: 'L',
        color: 'Pitch Black',
        quantity: 1,
        unitPrice: 1380,
        image:
          'https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=900&q=80',
      },
    ],
  },
];

const SEED_ADDRESSES = [
  {
    id: 'addr-1',
    label: 'Primary Residence',
    fullName: 'Aarav Mehta',
    phone: '+1 (212) 555-0194',
    line1: '420 Mercer Street, Apt 8B',
    city: 'New York',
    state: 'NY',
    postalCode: '10013',
    country: 'United States',
    isDefault: true,
  },
];

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => readStorage(USER_KEY, null));
  const [orders, setOrders] = useState(() =>
    USE_MOCK_DATA ? readStorage(ORDERS_KEY, SEED_ORDERS) : []
  );
  const [addresses, setAddresses] = useState(() =>
    USE_MOCK_DATA ? readStorage(ADDRESSES_KEY, SEED_ADDRESSES) : []
  );

  useEffect(() => {
    writeStorage(USER_KEY, user);
  }, [user]);

  useEffect(() => {
    if (USE_MOCK_DATA) writeStorage(ORDERS_KEY, orders);
  }, [orders]);

  useEffect(() => {
    if (USE_MOCK_DATA) writeStorage(ADDRESSES_KEY, addresses);
  }, [addresses]);

  const syncAccountData = useCallback(async () => {
    if (USE_MOCK_DATA) return;
    try {
      const [fetchedOrders, fetchedAddresses] = await Promise.all([
        orderService.getOrders(),
        authService.getAddresses(),
      ]);
      setOrders(fetchedOrders);
      setAddresses(fetchedAddresses);
    } catch {
      // Token may have expired; apiClient interceptor handles refresh/reset.
    }
  }, []);

  useEffect(() => {
    if (user && !USE_MOCK_DATA) {
      syncAccountData();
    } else if (!user && !USE_MOCK_DATA) {
      setOrders([]);
      setAddresses([]);
    }
  }, [user, syncAccountData]);

  const login = useCallback(async (credentials) => {
    const profile = await authService.login(credentials);
    setUser(profile);
    return profile;
  }, []);

  const register = useCallback(async (payload) => {
    const profile = await authService.register(payload);
    setUser(profile);
    return profile;
  }, []);

  const logout = useCallback(async () => {
    try {
      if (!USE_MOCK_DATA && user) {
        await authService.logout();
      }
    } catch {
      // Proceed with local logout even if token already expired.
    } finally {
      setUser(null);
      if (!USE_MOCK_DATA) {
        setOrders([]);
        setAddresses([]);
      }
    }
  }, [user]);

  const updateProfile = useCallback(
    async (updates) => {
      if (!USE_MOCK_DATA) {
        const updated = await authService.updateProfile(updates);
        setUser((prev) => (prev ? { ...prev, ...updated } : prev));
        return updated;
      }
      setUser((prev) => (prev ? { ...prev, ...updates } : prev));
      return updates;
    },
    []
  );

  const placeOrder = useCallback(async (orderPayload) => {
    const created = await orderService.submitOrder(orderPayload);
    setOrders((prev) => [created, ...prev]);
    return created;
  }, []);

  const refreshOrders = useCallback(async () => {
    if (USE_MOCK_DATA) return;
    const fetched = await orderService.getOrders();
    setOrders(fetched);
  }, []);

  const addAddress = useCallback(async (address) => {
    if (!USE_MOCK_DATA) {
      const created = await authService.createAddress(address);
      const list = await authService.getAddresses();
      setAddresses(list);
      return created;
    }
    setAddresses((prev) => {
      const nextId = `addr-${Date.now()}`;
      const normalized = address.isDefault
        ? prev.map((a) => ({ ...a, isDefault: false }))
        : prev;
      return [...normalized, { ...address, id: nextId }];
    });
    return address;
  }, []);

  const deleteAddress = useCallback(async (id) => {
    if (!USE_MOCK_DATA) {
      await authService.deleteAddress(id);
      setAddresses((prev) => prev.filter((addr) => addr.id !== id));
      return;
    }
    setAddresses((prev) => prev.filter((addr) => addr.id !== id));
  }, []);

  const setDefaultAddress = useCallback(async (id) => {
    if (!USE_MOCK_DATA) {
      await authService.updateAddress(id, { isDefault: true });
      const list = await authService.getAddresses();
      setAddresses(list);
      return;
    }
    setAddresses((prev) =>
      prev.map((addr) => ({ ...addr, isDefault: addr.id === id }))
    );
  }, []);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      orders,
      addresses,
      login,
      register,
      logout,
      updateProfile,
      placeOrder,
      refreshOrders,
      addAddress,
      deleteAddress,
      setDefaultAddress,
    }),
    [
      user,
      orders,
      addresses,
      login,
      register,
      logout,
      updateProfile,
      placeOrder,
      refreshOrders,
      addAddress,
      deleteAddress,
      setDefaultAddress,
    ]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
