import apiClient, { USE_MOCK_DATA } from './apiClient';

export const authService = {
  async login(credentials) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/auth/login', credentials);
      return data;
    }
    return {
      id: 'usr-tdv-01',
      name: credentials.email.split('@')[0].replace(/[._-]/g, ' '),
      email: credentials.email,
      phone: '+1 (212) 555-0194',
      tier: 'Vault Private Client',
      role: 'Customer',
      token: 'mock-frontend-session-token',
    };
  },

  async register(payload) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/auth/register', {
        name: payload.name,
        email: payload.email,
        phone: payload.phone || '',
        password: payload.password,
      });
      return data;
    }
    return {
      id: `usr-tdv-${Date.now()}`,
      name: payload.name,
      email: payload.email,
      phone: payload.phone || '',
      tier: 'Vault Member',
      role: 'Customer',
      token: 'mock-frontend-session-token',
    };
  },

  async logout() {
    if (USE_MOCK_DATA) return { ok: true };
    const { data } = await apiClient.post('/auth/logout');
    return data;
  },

  async forgotPassword(email) {
    if (USE_MOCK_DATA) {
      return { ok: true, message: 'Recovery link dispatched.' };
    }
    const { data } = await apiClient.post('/auth/forgot-password', { email });
    return data;
  },

  async resetPassword(payload) {
    if (USE_MOCK_DATA) return { ok: true };
    const { data } = await apiClient.post('/auth/reset-password', payload);
    return data;
  },

  async getCurrentUser() {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.get('/users/me');
    return data;
  },

  async updateProfile(updates) {
    if (USE_MOCK_DATA) return updates;
    const { data } = await apiClient.patch('/users/me', updates);
    return data;
  },

  async getAddresses() {
    if (USE_MOCK_DATA) return [];
    const { data } = await apiClient.get('/addresses');
    return data;
  },

  async createAddress(payload) {
    if (USE_MOCK_DATA) return { ...payload, id: `addr-${Date.now()}` };
    const { data } = await apiClient.post('/addresses', payload);
    return data;
  },

  async updateAddress(addressId, payload) {
    if (USE_MOCK_DATA) return payload;
    const { data } = await apiClient.patch(`/addresses/${addressId}`, payload);
    return data;
  },

  async deleteAddress(addressId) {
    if (USE_MOCK_DATA) return { ok: true };
    const { data } = await apiClient.delete(`/addresses/${addressId}`);
    return data;
  },
};
