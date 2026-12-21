import apiClient, { USE_MOCK_DATA } from './apiClient';

export const cartService = {
  async getCart() {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.get('/cart');
    return data;
  },

  async addItem({ productId, variantId, size, color, quantity = 1 }) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post('/cart/items', {
      product_id: productId,
      variant_id: variantId || null,
      size: size || null,
      color: color || null,
      quantity,
    });
    return data;
  },

  async updateItem(itemId, quantity) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.patch(`/cart/items/${itemId}`, { quantity });
    return data;
  },

  async removeItem(itemId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.delete(`/cart/items/${itemId}`);
    return data;
  },

  async clearCart() {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.delete('/cart');
    return data;
  },
};
