import apiClient, { USE_MOCK_DATA } from './apiClient';
import { INITIAL_BRANDS, mergeDynamicBrands } from '../data/brands';

export const brandService = {
  async getAllBrands(dynamicBrands = []) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/brands');
      return Array.isArray(data) ? data : [];
    }
    return mergeDynamicBrands(INITIAL_BRANDS, dynamicBrands);
  },

  async getBrandBySlug(slug, dynamicBrands = []) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get(`/brands/${slug}`);
      return data;
    }
    const all = mergeDynamicBrands(INITIAL_BRANDS, dynamicBrands);
    return all.find((brand) => brand.slug === slug) || null;
  },
};
