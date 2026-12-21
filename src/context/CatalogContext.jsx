import { createContext, useCallback, useEffect, useMemo, useState } from 'react';
import { USE_MOCK_DATA } from '../services/apiClient';
import { productService } from '../services/productService';
import { brandService } from '../services/brandService';
import { CATEGORIES } from '../data/categories';
import { INITIAL_BRANDS } from '../data/brands';
import { PRODUCTS } from '../data/products';

export const CatalogContext = createContext(null);

export function CatalogProvider({ children }) {
  const [products, setProducts] = useState(USE_MOCK_DATA ? PRODUCTS : []);
  const [brands, setBrands] = useState(USE_MOCK_DATA ? INITIAL_BRANDS : []);
  const [categories, setCategories] = useState(USE_MOCK_DATA ? CATEGORIES : []);
  const [loading, setLoading] = useState(!USE_MOCK_DATA);
  const [error, setError] = useState('');

  const refreshCatalog = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [fetchedProducts, fetchedBrands, fetchedCategories] =
        await Promise.all([
          productService.getAllProducts(),
          brandService.getAllBrands(),
          productService.getCategories(),
        ]);
      setProducts(fetchedProducts);
      setBrands(fetchedBrands);
      if (fetchedCategories.length > 0) {
        setCategories(fetchedCategories);
      }
    } catch (err) {
      setError(err?.message || 'Unable to load catalog from backend.');
      if (USE_MOCK_DATA) {
        setProducts(PRODUCTS);
        setBrands(INITIAL_BRANDS);
        setCategories(CATEGORIES);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshCatalog();
  }, [refreshCatalog]);

  /**
   * Supports registering additional brands dynamically at runtime.
   */
  const registerBrand = useCallback((newBrand) => {
    if (!newBrand?.slug || !newBrand?.name) return;
    setBrands((prev) => {
      if (prev.some((b) => b.slug === newBrand.slug)) return prev;
      return [...prev, newBrand];
    });
  }, []);

  const value = useMemo(
    () => ({
      products,
      brands,
      categories,
      loading,
      error,
      refreshCatalog,
      registerBrand,
    }),
    [products, brands, categories, loading, error, refreshCatalog, registerBrand]
  );

  return (
    <CatalogContext.Provider value={value}>{children}</CatalogContext.Provider>
  );
}
