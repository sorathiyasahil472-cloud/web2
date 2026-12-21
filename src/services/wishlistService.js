import apiClient, { USE_MOCK_DATA } from './apiClient';

export const wishlistService = {
  async getWishlist() {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.get('/wishlist');
    return data;
  },

  async addItem(productId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post('/wishlist/items', {
      product_id: productId,
    });
    return data;
  },

  async removeItem(productId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.delete(`/wishlist/items/${productId}`);
    return data;
  },

  async moveToCart(productId, payload = {}) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post(
      `/wishlist/items/${productId}/move-to-cart`,
      payload
    );
    return data;
  },
};
