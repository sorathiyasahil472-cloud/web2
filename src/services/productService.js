import apiClient, { USE_MOCK_DATA } from './apiClient';
import { PRODUCTS } from '../data/products';
import { CATEGORIES } from '../data/categories';

export const productService = {
  async getAllProducts(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/products', {
        params: { page: 1, page_size: 100, ...params },
      });
      return Array.isArray(data) ? data : data?.items || [];
    }
    return [...PRODUCTS];
  },

  async searchProducts(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/products', { params });
      return data;
    }
    return {
      items: [...PRODUCTS],
      total: PRODUCTS.length,
      page: 1,
      page_size: PRODUCTS.length,
      total_pages: 1,
    };
  },

  async getCategories() {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/categories');
      return Array.isArray(data) ? data : [];
    }
    return [...CATEGORIES];
  },

  async getProductById(id) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get(`/products/${id}`);
      return data;
    }
    return PRODUCTS.find((item) => item.id === id) || null;
  },

  async getRelatedProducts(product, limit = 4) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get(`/products/${product.id}/related`, {
        params: { limit },
      });
      return Array.isArray(data) ? data : [];
    }
    return PRODUCTS.filter(
      (item) =>
        item.id !== product.id &&
        (item.brandSlug === product.brandSlug ||
          item.categorySlug === product.categorySlug)
    ).slice(0, limit);
  },
};
