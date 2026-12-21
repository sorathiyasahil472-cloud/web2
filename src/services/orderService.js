import apiClient, { USE_MOCK_DATA } from './apiClient';

export const orderService = {
  async submitOrder(payload) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/orders', payload);
      return data;
    }
    return {
      id: `TDV-${Math.floor(100000 + Math.random() * 900000)}`,
      createdAt: new Date().toISOString(),
      status: 'Confirmed',
      ...payload,
    };
  },

  async getOrders() {
    if (USE_MOCK_DATA) return [];
    const { data } = await apiClient.get('/orders');
    return Array.isArray(data) ? data : [];
  },

  async getOrderById(orderId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.get(`/orders/${orderId}`);
    return data;
  },

  async cancelOrder(orderId, reason = 'Cancelled by customer') {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post(`/orders/${orderId}/cancel`, { reason });
    return data;
  },

  async createPaymentOrder(payload) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post('/payments/create-order', payload);
    return data;
  },

  async verifyPayment(payload) {
    if (USE_MOCK_DATA) return { ok: true };
    const { data } = await apiClient.post('/payments/verify', payload);
    return data;
  },

  async validateCoupon(code, subtotal) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post('/coupons/validate', { code, subtotal });
    return data;
  },
};
