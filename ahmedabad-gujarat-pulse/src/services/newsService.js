import apiClient, { USE_MOCK_DATA } from './apiClient';
import { ARTICLES } from '../data/articles';
import {
  CAFES_DATA,
  CIVIC_WIDGETS_DEMO,
  EVENTS_DATA,
  STUDENT_UPDATES,
} from '../data/lifestyle';

/**
 * News & civic data service wired to FastAPI /api/v1 with optional mock fallback.
 */
export const newsService = {
  async getArticlesPaged(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/articles', {
        params: { page: 1, page_size: 24, ...params },
      });
      if (Array.isArray(data)) {
        return { items: data, total: data.length, page: 1, total_pages: 1 };
      }
      return {
        items: data?.items || [],
        total: data?.total ?? (data?.items?.length || 0),
        page: data?.page ?? 1,
        total_pages: data?.total_pages ?? 1,
      };
    }

    const items = await this.getArticles(params);
    return { items, total: items.length, page: 1, total_pages: 1 };
  },

  async getArticles(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/articles', {
        params: { page: 1, page_size: 50, ...params },
      });
      return Array.isArray(data) ? data : data?.items || [];
    }

    let list = [...ARTICLES];
    if (params.category) {
      list = list.filter(
        (item) => item.category.toLowerCase() === params.category.toLowerCase()
      );
    }
    if (params.city) {
      list = list.filter(
        (item) => item.city.toLowerCase() === params.city.toLowerCase()
      );
    }
    return list;
  },

  async getArticleBySlugOrId(idOrSlug, lang = 'en') {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get(`/articles/${idOrSlug}`, {
        params: { lang },
      });
      return data;
    }
    return (
      ARTICLES.find((a) => a.id === idOrSlug || a.slug === idOrSlug) || null
    );
  },

  async getRelatedArticles(idOrSlug, lang = 'en', limit = 3) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get(`/articles/${idOrSlug}/related`, {
        params: { lang, limit },
      });
      return Array.isArray(data) ? data : [];
    }
    return [];
  },

  async getEvents(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/events', { params });
      return Array.isArray(data) ? data : [];
    }
    return EVENTS_DATA;
  },

  async getCafes(params = {}) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/businesses', { params });
      return Array.isArray(data) ? data : [];
    }
    return CAFES_DATA;
  },

  async getStudentUpdates() {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/articles', {
        params: { category: 'Student Life', page: 1, page_size: 12 },
      });
      const items = Array.isArray(data) ? data : data?.items || [];
      if (items.length > 0) {
        return items.map((item) => ({
          id: item.id,
          tag: item.tags?.[0] || 'Campus',
          institution: item.author?.desk || 'University Desk',
          title: item.localizedHeadline || item.headline?.en || '',
          deadline: 'Active Notice',
          city: item.city || 'Ahmedabad',
          summary: item.localizedSummary || item.summary?.en || '',
        }));
      }
      return [];
    }
    return STUDENT_UPDATES;
  },

  async getCivicWidgets() {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.get('/traffic/civic-widgets');
      return data;
    }
    return CIVIC_WIDGETS_DEMO;
  },

  async subscribeNewsletter(email) {
    if (!USE_MOCK_DATA) {
      const { data } = await apiClient.post('/newsletter/subscribe', { email });
      return data;
    }
    return { ok: true, email, subscribedAt: new Date().toISOString() };
  },
};
