import apiClient from './apiClient';
import { ARTICLES } from '../data/articles';
import {
  CAFES_DATA,
  CIVIC_WIDGETS_DEMO,
  EVENTS_DATA,
  STUDENT_UPDATES,
} from '../data/lifestyle';

const USE_MOCK = import.meta.env.VITE_USE_MOCK_DATA !== 'false';

/**
 * News & civic data service with FastAPI-ready endpoints and local mock fallback.
 */
export const newsService = {
  async getArticles(params = {}) {
    if (!USE_MOCK) {
      const { data } = await apiClient.get('/articles', { params });
      return data;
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

  async getArticleBySlugOrId(idOrSlug) {
    if (!USE_MOCK) {
      const { data } = await apiClient.get(`/articles/${idOrSlug}`);
      return data;
    }
    return (
      ARTICLES.find((a) => a.id === idOrSlug || a.slug === idOrSlug) || null
    );
  },

  async getEvents() {
    if (!USE_MOCK) {
      const { data } = await apiClient.get('/events');
      return data;
    }
    return EVENTS_DATA;
  },

  async getCafes() {
    if (!USE_MOCK) {
      const { data } = await apiClient.get('/cafes');
      return data;
    }
    return CAFES_DATA;
  },

  async getStudentUpdates() {
    if (!USE_MOCK) {
      const { data } = await apiClient.get('/student-updates');
      return data;
    }
    return STUDENT_UPDATES;
  },

  async getCivicWidgets() {
    if (!USE_MOCK) {
      const { data } = await apiClient.get('/civic/widgets');
      return data;
    }
    return CIVIC_WIDGETS_DEMO;
  },

  async subscribeNewsletter(email) {
    if (!USE_MOCK) {
      const { data } = await apiClient.post('/newsletter/subscribe', { email });
      return data;
    }
    return { ok: true, email, subscribedAt: new Date().toISOString() };
  },
};
