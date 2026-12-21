import axios from 'axios';

function resolveApiBaseUrl(rawUrl) {
  const value = (rawUrl || 'http://localhost:8000/api/v1').trim();
  const withProtocol = /^https?:\/\//i.test(value) ? value : `https://${value}`;
  return withProtocol.endsWith('/api/v1')
    ? withProtocol
    : `${withProtocol.replace(/\/+$/, '')}/api/v1`;
}

const API_BASE_URL = resolveApiBaseUrl(import.meta.env.VITE_API_BASE_URL);

export const USE_MOCK_DATA =
  import.meta.env.VITE_USE_MOCK_DATA === 'true';

/**
 * Shared Axios instance configured for Python FastAPI REST API integration.
 */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 12000,
  headers: {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  try {
    const rawUser = localStorage.getItem('tdv_auth_user');
    if (rawUser) {
      const parsed = JSON.parse(rawUser);
      const token = parsed?.access_token || parsed?.token;
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
  } catch {
    // Proceed without auth header if local storage is unavailable.
  }
  return config;
});

let refreshPromise = null;

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('/auth/login') &&
      !originalRequest.url?.includes('/auth/register') &&
      !originalRequest.url?.includes('/auth/refresh')
    ) {
      originalRequest._retry = true;
      try {
        const rawUser = localStorage.getItem('tdv_auth_user');
        const parsed = rawUser ? JSON.parse(rawUser) : null;
        if (parsed?.refresh_token) {
          if (!refreshPromise) {
            refreshPromise = axios
              .post(`${API_BASE_URL}/auth/refresh`, {
                refresh_token: parsed.refresh_token,
              })
              .finally(() => {
                refreshPromise = null;
              });
          }
          const { data } = await refreshPromise;
          localStorage.setItem('tdv_auth_user', JSON.stringify(data));
          originalRequest.headers.Authorization = `Bearer ${data.access_token || data.token}`;
          return apiClient(originalRequest);
        }
      } catch {
        localStorage.removeItem('tdv_auth_user');
      }
    }
    return Promise.reject(error);
  }
);

export function extractApiError(error, fallback = 'Something went wrong. Please try again.') {
  const detail = error?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
  if (error?.message) return error.message;
  return fallback;
}

export default apiClient;
