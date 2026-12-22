import apiClient, { USE_MOCK_DATA } from './apiClient';

export const authService = {
  async login({ email, password }) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/auth/login', { email, password });
      return data;
    }
    const derivedName = email.split('@')[0].replace(/[._-]/g, ' ');
    return {
      id: `usr_${Date.now()}`,
      name: derivedName.charAt(0).toUpperCase() + derivedName.slice(1),
      email,
      city: 'Ahmedabad',
      preferredLanguage: 'en',
      joinedAt: '2026-12-18',
      token: 'demo-jwt-placeholder',
    };
  },

  async register({ name, email, password, city = 'Ahmedabad' }) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/auth/register', {
        name,
        email,
        password,
        city,
      });
      return data;
    }
    return {
      id: `usr_${Date.now()}`,
      name,
      email,
      city,
      preferredLanguage: 'en',
      joinedAt: new Date().toISOString().slice(0, 10),
      token: 'demo-jwt-placeholder',
    };
  },

  async logout() {
    if (USE_MOCK_DATA) return { ok: true };
    const { data } = await apiClient.post('/auth/logout');
    return data;
  },

  async updateProfile(updates) {
    if (USE_MOCK_DATA) return updates;
    const { data } = await apiClient.patch('/users/me', updates);
    return data;
  },

  async getBookmarks(lang = 'en') {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.get('/bookmarks', { params: { lang } });
    return data;
  },

  async addBookmark(articleId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.post('/bookmarks', { article_id: articleId });
    return data;
  },

  async removeBookmark(articleId) {
    if (USE_MOCK_DATA) return null;
    const { data } = await apiClient.delete(`/bookmarks/${articleId}`);
    return data;
  },
};
